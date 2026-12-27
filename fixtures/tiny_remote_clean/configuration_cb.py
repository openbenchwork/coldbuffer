from transformers import PretrainedConfig


class CBConfig(PretrainedConfig):
    model_type = "cb_synthetic"

    def __init__(
        self,
        hidden_size=16,
        num_hidden_layers=2,
        num_attention_heads=2,
        vocab_size=64,
        max_position_embeddings=16,
        buffer_kinds=None,
        init_mode="clean",
        variant="flat",
        mutation_id="",
        cb_layers=None,
        **kwargs,
    ):
        self.cb_layers = cb_layers if cb_layers is not None else num_hidden_layers
        self.hidden_size = hidden_size
        self.num_hidden_layers = num_hidden_layers
        self.num_attention_heads = num_attention_heads
        self.vocab_size = vocab_size
        self.max_position_embeddings = max_position_embeddings
        self.buffer_kinds = buffer_kinds or []
        self.init_mode = init_mode
        self.variant = variant
        self.mutation_id = mutation_id
        super().__init__(**kwargs)
