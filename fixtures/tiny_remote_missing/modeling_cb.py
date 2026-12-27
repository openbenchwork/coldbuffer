import torch
from torch import nn
from transformers import PreTrainedModel
from transformers.modeling_outputs import BaseModelOutput

from .configuration_cb import CBConfig


class CBBufferUnit(nn.Module):
    def __init__(self, config, layer_idx=0):
        super().__init__()
        self.layer_idx = int(layer_idx)
        self.kinds = list(config.buffer_kinds)
        self.dim = max(2, int(config.hidden_size // max(1, config.num_attention_heads)))
        self.max_pos = int(config.max_position_embeddings)
        if "position_ids" in self.kinds:
            self.register_buffer(
                "position_ids", torch.arange(self.max_pos, dtype=torch.int64), persistent=False
            )
        if "inv_freq" in self.kinds:
            inv = 1.0 / (
                10000.0
                ** (torch.arange(0, self.dim, 2, dtype=torch.float32) / self.dim)
            )
            half = max(1, self.dim // 2)
            pos = torch.arange(self.max_pos, dtype=torch.float32)
            self.register_buffer("inv_freq", inv, persistent=False)
            self.register_buffer(
                "cos_cached", torch.cos(torch.outer(pos, inv[:half])), persistent=False
            )
            self.register_buffer(
                "sin_cached", torch.sin(torch.outer(pos, inv[:half])), persistent=False
            )
        if "decay" in self.kinds:
            self.register_buffer(
                "decay_slope",
                torch.linspace(0.25, 0.95, self.max_pos, dtype=torch.float32)
                + 0.01 * self.layer_idx,
                persistent=False,
            )
        if "mask" in self.kinds:
            self.register_buffer(
                "causal_mask",
                torch.tril(torch.ones(self.max_pos, self.max_pos, dtype=torch.bool)),
                persistent=False,
            )
        if "ints" in self.kinds:
            self.register_buffer(
                "slot_ids",
                torch.arange(self.max_pos, dtype=torch.int64) * 3 + 1,
                persistent=False,
            )
        if "constant" in self.kinds:
            self.register_buffer(
                "scale_vec",
                torch.full((self.dim,), 1.25 + 0.5 * self.layer_idx, dtype=torch.float32),
                persistent=False,
            )

    def _templates(self):
        out = {}
        dim = self.dim
        max_pos = self.max_pos
        if "position_ids" in self.kinds:
            out["position_ids"] = torch.arange(max_pos, dtype=torch.int64)
        if "inv_freq" in self.kinds:
            inv = 1.0 / (10000.0 ** (torch.arange(0, dim, 2, dtype=torch.float32) / dim))
            half = max(1, dim // 2)
            pos = torch.arange(max_pos, dtype=torch.float32)
            out["inv_freq"] = inv
            out["cos_cached"] = torch.cos(torch.outer(pos, inv[:half]))
            out["sin_cached"] = torch.sin(torch.outer(pos, inv[:half]))
        if "decay" in self.kinds:
            out["decay_slope"] = (
                torch.linspace(0.25, 0.95, max_pos, dtype=torch.float32)
                + 0.01 * self.layer_idx
            )
        if "mask" in self.kinds:
            out["causal_mask"] = torch.tril(torch.ones(max_pos, max_pos, dtype=torch.bool))
        if "ints" in self.kinds:
            out["slot_ids"] = torch.arange(max_pos, dtype=torch.int64) * 3 + 1
        if "constant" in self.kinds:
            out["scale_vec"] = torch.full(
                (dim,), 1.25 + 0.5 * self.layer_idx, dtype=torch.float32
            )
        return out

    def cb_init_buffers(self, mode):
        templates = self._templates()
        if mode == "clean":
            for name, value in templates.items():
                buf = getattr(self, name)
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return
        if mode == "missing":
            return
        if mode == "half":
            # Write only the first half; the rest stays whatever the loader gave.
            for name, value in templates.items():
                buf = getattr(self, name)
                flat_val = value.to(device=buf.device, dtype=buf.dtype).reshape(-1)
                n = max(1, flat_val.numel() // 2)
                flat_buf = buf.reshape(-1)
                flat_buf[:n].copy_(flat_val[:n])
            return
        if mode == "only_layer0":
            if self.layer_idx != 0:
                return
            for name, value in templates.items():
                buf = getattr(self, name)
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return
        if mode == "only_even":
            if self.layer_idx % 2 != 0:
                return
            for name, value in templates.items():
                buf = getattr(self, name)
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return
        if mode == "skip_last":
            names = sorted(templates)
            for name in names[:-1]:
                value = templates[name]
                buf = getattr(self, name)
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return
        if mode == "skip_first":
            names = sorted(templates)
            for name in names[1:]:
                value = templates[name]
                buf = getattr(self, name)
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return
        if mode == "skip_int":
            for name, value in templates.items():
                buf = getattr(self, name)
                if not buf.is_floating_point():
                    continue
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return
        if mode == "skip_float":
            for name, value in templates.items():
                buf = getattr(self, name)
                if buf.is_floating_point():
                    continue
                buf.copy_(value.to(device=buf.device, dtype=buf.dtype))
            return


class CBPreTrainedModel(PreTrainedModel):
    config_class = CBConfig

    def _init_weights(self, module):
        if isinstance(module, CBBufferUnit):
            module.cb_init_buffers(self.config.init_mode)
        elif isinstance(module, nn.Linear):
            module.weight.data.normal_(mean=0.0, std=0.02)
            if module.bias is not None:
                module.bias.data.zero_()
        elif isinstance(module, nn.Embedding):
            module.weight.data.normal_(mean=0.0, std=0.02)
        elif isinstance(module, nn.LayerNorm):
            module.weight.data.fill_(1.0)
            module.bias.data.zero_()


VARIANT = 'flat'


class CBModel(CBPreTrainedModel):
    def __init__(self, config):
        super().__init__(config)
        self.embed = nn.Embedding(config.vocab_size, config.hidden_size)
        if VARIANT == "single":
            self.pos = CBBufferUnit(config, layer_idx=0)
            self.proj = nn.Linear(config.hidden_size, config.hidden_size)
        elif VARIANT == "nested":
            self.blocks = nn.ModuleList([])
            for i in range(getattr(config, "cb_layers", config.num_hidden_layers)):
                block = nn.Module()
                block.attention = nn.Module()
                block.attention.rotary = CBBufferUnit(config, layer_idx=i)
                block.attention.q_proj = nn.Linear(config.hidden_size, config.hidden_size)
                block.mlp = nn.Linear(config.hidden_size, config.hidden_size)
                self.blocks.append(block)
        elif VARIANT == "dual":
            self.left = CBBufferUnit(config, layer_idx=0)
            self.right = CBBufferUnit(config, layer_idx=1)
            self.proj = nn.Linear(config.hidden_size, config.hidden_size)
        else:  # flat
            self.rotary = CBBufferUnit(config, layer_idx=0)
            self.layers = nn.ModuleList([])
            for i in range(getattr(config, "cb_layers", config.num_hidden_layers)):
                layer = nn.Module()
                layer.unit = CBBufferUnit(config, layer_idx=i)
                layer.proj = nn.Linear(config.hidden_size, config.hidden_size)
                self.layers.append(layer)
        self.norm = nn.LayerNorm(config.hidden_size)
        self.post_init()

    def forward(self, input_ids=None, **kwargs):
        h = self.embed(input_ids) if input_ids is not None else torch.zeros(1, self.config.hidden_size)
        return BaseModelOutput(last_hidden_state=h)
