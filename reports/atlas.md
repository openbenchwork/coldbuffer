# coldbuffer atlas

Static atlas generated from checked-in reports by `experiments/build_atlas.py`.

## Summary

- Gate passed: `True`
- Corpus candidates: 590 attempted, 236 definitive verdicts
- Affected: 136 (`corrupted_buffers`: 40, `removed_api_import_error`: 96); clean: 100; skipped: 10
- Cited failures reproduced: 4/5
- Native controls: 62 scanned, 0 flagged (FP rate 0.0)
- Injected buffer faults: 108/108 detected (recall 1.0)
- Generated patches: 41/43 fixed bitwise (rate 0.9534883720930233)

## Affected repos (buffer corruption)

| repo | pinned revision | mismatched non-persistent buffers | config shim |
|---|---|---|---|
| `Edge0/Audio8-ASR-0.1B` | `301135bbedbcd4fffdcbc0c3a5ef15b78087b3e6` | 1: audio_encoder.positional_embedding.positional_embedding |  |
| `KBlueLeaf/TIPO-v2.1-1B-A200M` | `f5a318524a4ab30cdbbf51816cf406170f454e65` | 1: rotary_emb.inv_freq |  |
| `Maple728/TimeMoE-50M` | `446753ee48ff3726d0606a81d0092d54acee995e` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `Nanbeige/Nanbeige4.2-3B` | `b82e54bd609793562a75cbf9337970a93369eab5` | 1: layers.0.self_attn.rotary_emb.inv_freq |  |
| `OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5` | `d6c6076c164060c822fbc6ef9fce409cb5f99cc6` | 2: local_transformer.h.0.attn.rotary_emb.inv_freq, transformer.rotary_emb.inv_freq |  |
| `Qwen/Qwen2.5-Math-PRM-7B` | `0610740060112df12585d00a1c5f4624d2f59051` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `Qwen/Qwen2.5-Math-RM-72B` | `32aa4aae9021d3e2258694ec0ac6d3b4a68f013b` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `baichuan-inc/Baichuan-7B` | `5d86e56a58fe4a5b3292cd9bb7468afef6f93eab` | 2: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `bespokelabs/Bespoke-MiniCheck-7B` | `1ed7786bcda3fa1dc35f7c4ed9e3f36b785d33b8` | 1: model.layers.0.attention.rotary_emb.inv_freq |  |
| `bosonai/higgs-audio-v3-8b-stt` | `ba07b289dedbdfa67bec76ea76ea88277b691972` | 2: rotary_emb.inv_freq, rotary_emb.original_inv_freq |  |
| `bosonai/higgs-audio-v3-stt` | `2ffd1aa39f5a1266931e405cba12e404a9f994b2` | 2: rotary_emb.inv_freq, rotary_emb.original_inv_freq |  |
| `chujiezheng/internlm2-chat-20b-ExPO` | `201b7bd4dff7cc055bc47b83bdf6b9e07867cb0f` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `chujiezheng/internlm2-chat-7b-ExPO` | `1251176caa0686d7c5dbe48099840c9e6fb8a488` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `dangvantuan/vietnamese-document-embedding` | `6fa4e2f8ed2d33120b0f4442cc81f8f973c3f56b` | 4: embeddings.position_ids, embeddings.rotary_emb.cos_cached, embeddings.rotary_emb.inv_freq, embeddings.rotary_emb.sin_cached |  |
| `dots-studio/dots.ocr` | `c0111ce6bc07803dbc267932ffef0ae3a51dc951` | 1: vision_tower.rotary_pos_emb.inv_freq |  |
| `explosion-testing/falcon-test` | `24ff3d5fd83b4d174888356f20e61349f6cbf467` | 1: h.0.self_attention.maybe_rotary.inv_freq |  |
| `internlm/internlm-chat-7b` | `4e2d2e185058a4cbaa2377ba1bb993eb599ce492` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `internlm/internlm2-1_8b-reward` | `25f3593492ab4625ce00fce8c5e67802d6e702ca` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `internlm/internlm2-20b` | `af48d6d57606928a8cb987bad20f59086b7c34f0` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `internlm/internlm2-7b` | `8fbef1b948aa2f021030c942308f123e9ffe58bf` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `internlm/internlm2-base-20b` | `e8731302f49d87d0ff4bcd3037e227b089d7efed` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `internlm/internlm2-base-7b` | `4d75220a242b74e5ae832e9553446cb4c205ee28` | 1: model.layers.0.attention.rotary_emb.inv_freq | rope_scaling_identity |
| `internlm/internlm2-chat-20b` | `d606d418463ca058a8338e6ce4ba0f200aab15c1` | 1: model.layers.0.attention.rotary_emb.inv_freq |  |
| `internlm/internlm2-chat-7b` | `c2ba64483dc50b3f8eb2d8271c4b9877a79ed2e2` | 1: model.layers.0.attention.rotary_emb.inv_freq |  |
| `internlm/internlm2_5-7b-chat` | `eb72b541689b0432dade0435feb339b89fdd39ff` | 1: model.layers.0.attention.rotary_emb.inv_freq |  |
| `optimum-intel-internal-testing/tiny-random-aquilachat` | `3ef8be0ae124ee31b171ee591907ce30367b038c` | 2: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `optimum-intel-internal-testing/tiny-random-exaone` | `9bb0c0f505f99d413361d1211879fc72c279fdcc` | 2: transformer.h.0.attn.attention.rotary.inv_freq, transformer.rotary.inv_freq |  |
| `optimum-intel-internal-testing/tiny-random-internlm` | `fd0218f53728647b2cb043e51efe1f7e1fd2933c` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `optimum-intel-internal-testing/tiny-random-internlm2` | `7d8c14a2ed3d249bf543ae7a37820b326034a64a` | 3: model.layers.0.attention.rotary_emb.cos_cached, model.layers.0.attention.rotary_emb.inv_freq, model.layers.0.attention.rotary_emb.sin_cached | rope_scaling_identity |
| `optimum-intel-internal-testing/tiny-random-xverse` | `9ebeea38e798607d33c199a53d8a0fbc15de00f8` | 2: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `pfnet/plamo-embedding-1b` | `51507f82e5884f7a9f2306038cfd4104b56748de` | 3: layers.layers.0.self_attn.rotary_emb.cos_cached, layers.layers.0.self_attn.rotary_emb.inv_freq, layers.layers.0.self_attn.rotary_emb.sin_cached |  |
| `qnguyen3/nanoLLaVA` | `13d60cec183a86755afed64da495fcc2c382ea80` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `thuml/sundial-base-128m` | `3212e42564493f520593e5414af4367fc4b49226` | 3: model.layers.0.self_attn.rotary_emb.cos_cached, model.layers.0.self_attn.rotary_emb.inv_freq, model.layers.0.self_attn.rotary_emb.sin_cached |  |
| `tiiuae/falcon-40b` | `05ab2ee8d6b593bdbab17d728de5c028a7a94d83` | 1: h.0.self_attention.maybe_rotary.inv_freq |  |
| `tiiuae/falcon-7b` | `ec89142b67d748a1865ea4451372db8313ada0d8` | 1: h.0.self_attention.maybe_rotary.inv_freq |  |
| `tiiuae/falcon-7b-instruct` | `8782b5c5d8c9290412416618f36a133653e85285` | 1: h.0.self_attention.maybe_rotary.inv_freq |  |
| `vilsonrodrigues/falcon-7b-instruct-sharded` | `0e7ea20c0bfd0665eaf3835f1efd12a0e8f02d90` | 1: h.0.self_attention.maybe_rotary.inv_freq |  |
| `vllm-sr/d3-flash` | `67e03e1bc157961c582ee7c6a35d9b15fada3dec` | 4: language_model.rotary_emb.inv_freq, language_model.rotary_emb.original_inv_freq, visual.rotary_emb.inv_freq, visual.rotary_emb.original_inv_freq |  |
| `vllm-sr/d3-mini` | `df99bf4ca4418bc6908ee68e9b7479af1f3b8800` | 4: language_model.rotary_emb.inv_freq, language_model.rotary_emb.original_inv_freq, visual.rotary_emb.inv_freq, visual.rotary_emb.original_inv_freq |  |
| `zenosai/MonkeyOCRv2-B-Parsing` | `e8871a0057c98378219b369f924a25ba10f392bf` | 1: vision_tower.rotary_pos_emb.inv_freq |  |

## Affected repos (removed Transformers API import failures)

| repo | pinned revision | missing API | missing module |
|---|---|---|---|
| `3loi/SER-Odyssey-Baseline-WavLM-Multi-Attributes` | `00d0e12ba9bf957f5aeea36e8663c8c61cb50ac9` | `PretrainedConfig` | `transformers.modeling_utils` |
| `ATH-MaaS/Ovis1.6-Gemma2-9B` | `12bef7aa20342acad19134979ba275b49ead2523` | `HybridCache` | `transformers.cache_utils` |
| `ATH-MaaS/Ovis1.6-Llama3.2-3B` | `b8d93d7468f47fd803eb26ec2c1bc2d7e5fba60e` | `HybridCache` | `transformers.cache_utils` |
| `BAAI/bge-reranker-v2.5-gemma2-lightweight` | `fabc9f6f51698e30890300fa3917f0560fdbcd75` | `Gemma2FlashAttention2` | `transformers.models.gemma2.modeling_gemma2` |
| `ByteDance-Seed/academic-ds-9B` | `2a205727f616995ad4aba57806f8e2d0d2f28743` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `GritLM/GritLM-8x7B` | `a7168fbc12ee4c106653b68f5a740490549caeab` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `InstaDeepAI/nucleotide-transformer-v2-500m-multi-species` | `06615c1660c892fc199840c18123f8385b3542a8` | `find_pruneable_heads_and_indices` | `transformers.pytorch_utils` |
| `InstaDeepAI/nucleotide-transformer-v2-50m-multi-species` | `81b29e5786726d891dbf929404ef20adca5b36f1` | `find_pruneable_heads_and_indices` | `transformers.pytorch_utils` |
| `LGAI-EXAONE/EXAONE-3.5-2.4B-Instruct` | `ccce25bd39c141fe053e0bc75818a8f5fe962802` | `use_kernel_func_from_hub` | `transformers.integrations` |
| `LGAI-EXAONE/EXAONE-3.5-32B-Instruct` | `3d27aab477c042df2e174d36eea47b77c8871ef0` | `use_kernel_func_from_hub` | `transformers.integrations` |
| `LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct` | `553ea250b9a5317231459279d5847d6cf955b9aa` | `use_kernel_func_from_hub` | `transformers.integrations` |
| `LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-AWQ` | `e50260813863d02f6aafb889bb2820d447704c6c` | `use_kernel_func_from_hub` | `transformers.integrations` |
| `Lajavaness/bilingual-embedding-small` | `80f7adb74544464c380b0c5dfda441f075400043` | `onnx` | `transformers.onnx` |
| `McGill-NLP/LLM2Vec-Mistral-7B-Instruct-v2-mntp` | `e76f9757923897a0c5204b3075f1062f484d033b` | `MistralFlashAttention2` | `transformers.models.mistral.modeling_mistral` |
| `MiniMaxAI/MiniMax-M1-40k` | `2d1d1c2f00c97fc1245bfce7648649b76e0a8e6e` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `MiniMaxAI/MiniMax-M2` | `2a6104622dd83ee7e424e7d218736021a56745bd` | `OutputRecorder` | `transformers.utils.generic` |
| `MiniMaxAI/MiniMax-M2.1` | `369ab97103ad5fa93f79081d1733529520d408fa` | `OutputRecorder` | `transformers.utils.generic` |
| `MiniMaxAI/MiniMax-M2.5` | `36f171c15db66576b4b40a4011eb77fe9ac770c2` | `OutputRecorder` | `transformers.utils.generic` |
| `MiniMaxAI/MiniMax-M2.7` | `0a6536713b0b03f3be97494e5cf8d22f668a3164` | `OutputRecorder` | `transformers.utils.generic` |
| `PerceptronAI/Isaac-0.2-2B-Preview` | `938e8b6db01f37fe4c13ff240e14151085923ca0` | `DefaultFastImageProcessorKwargs` | `transformers.image_processing_utils_fast` |
| `RLHFlow/ArmoRM-Llama3-8B-v0.1` | `eb2676d20da2f2d41082289d23c59b9f7427f955` | `LLAMA_INPUTS_DOCSTRING` | `transformers.models.llama.modeling_llama` |
| `RedHatAI/DeepSeek-Coder-V2-Lite-Instruct-FP8` | `568876b2573490725f6b7dc334b89db3b04082cd` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `RedHatAI/DeepSeek-V2.5-1210-FP8` | `5b95b9289e87298f9066f741935857252acfc277` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `Salesforce/codegen2-16B_P` | `14bcc89999feb32d9ee3c51388aa4d8ac134124d` | `onnx` | `transformers.onnx` |
| `Tochka-AI/ruRoPEBert-e5-base-2k` | `2cb99471f875086cb684708d195d6e7db13f6644` | `find_pruneable_heads_and_indices` | `transformers.pytorch_utils` |
| `XiaomiMiMo/MiMo-V2-Flash` | `7bcd25152243a37043045e8196144c8b65e11494` | `MiMoV2FlashModel` | `transformers_modules.cb_work.68f95bd196c833f5.modeling_mimo_v2_flash` |
| `XingChen-AGI/Xing4.1-Preview` | `0b056837dd19d4348e8d71395b340e7af0236382` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `XingChen-AGI/Xing4.1-Preview-NVFP4` | `52f06b0edae6819327cbb34c409afe4ccf9b9a81` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `axolotl-ai-co/DeepSeek-V3-11M` | `ee688e4e1407f3407c530d49a1f483cb94ebcc74` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `aynetdia/babylm-mtp-gpt2` | `fe740c2c6aebadc8a9fdf2d811446e235ba676c1` | `model_parallel_utils` | `transformers.utils.model_parallel_utils` |
| `baidu/Unlimited-OCR` | `17613a82366d5139300f00cf8984aef90dbfe57f` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `baidu/Unlimited-OCR-2` | `cb16b920ec2249c4b280f3aa67942e00b5099122` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `baidu/Unlimited-SVG` | `63a509cb38ff64917dbc76662bf2fdf4856e47b2` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `baseten/DeepSeek-V3-FP4` | `874c3a0cdf4ae66013fa947c11965366c434f845` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `bigcode/santacoder` | `bb3be599767d93ce716293e9193c027e855a9524` | `onnx` | `transformers.onnx` |
| `deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct` | `e434a23f91ba5b4923cf6c9d9a238eb4a08e3a11` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-OCR` | `9f30c71f441d010e5429c532364a86705536c53a` | `LlamaFlashAttention2` | `transformers.models.llama.modeling_llama` |
| `deepseek-ai/DeepSeek-OCR-2` | `aaa02f3811945a91062062994c5c4a3f4c0af2b0` | `LlamaFlashAttention2` | `transformers.models.llama.modeling_llama` |
| `deepseek-ai/DeepSeek-R1` | `56d4cbbb4d29f4355bab4b9a39ccb717a14ad5ad` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-R1-0528` | `4236a6af538feda4548eca9ab308586007567f52` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V2` | `4461458f186c35188585855f28f77af5661ad489` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V2-Chat` | `8e3f5f6c2226787e41ba3e9283a06389d178c926` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V2-Lite` | `604d5664dddd88a0433dbae533b7fe9472482de0` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V2-Lite-Chat` | `85864749cd611b4353ce1decdb286193298f64c7` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V3` | `e815299b0bcbac849fa540c768ef21845365c9eb` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V3-0324` | `e9b33add76883f293d6bf61f6bd89b497e80e335` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/DeepSeek-V3.1` | `c0781d039fb7a1ba2abc4add0bdc293e92d2b8db` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `deepseek-ai/deepseek-moe-16b-chat` | `eefd8ac7e8dc90e095129fe1a537d5e236b2e57c` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `eagle618/deepseek-v3-random` | `b1d566c0b04f95ed9f37582aead6dacbd7586161` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `eagle618/eagle-deepseek-v3-random` | `8bafb3e411c3ee223c560bdda7a33322ea3edcb3` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `inclusionAI/Ling-mini-2.0` | `a810f6416bc4e1e29c9d7f271dd2fa7e56e71eab` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `internlm/Intern-S1-Pro` | `054ef1ef4bb7eaf0543502954e34dfb082f4fad9` | `OutputRecorder` | `transformers.utils.generic` |
| `internlm/internlm3-8b-instruct` | `28c99415adaf61767bd1c619f4f99f308fdfd223` | `LossKwargs` | `transformers.utils` |
| `jinaai/jina-clip-v1` | `ceb3e44ca4d6eceaa4f3fb58b1c1a5748b3f29b6` | `clip_loss` | `transformers.models.clip.modeling_clip` |
| `jinaai/jina-clip-v2` | `e10d47f5691d0454a0fb5d13f46f2199b74cb436` | `clip_loss` | `transformers.models.clip.modeling_clip` |
| `jinaai/jina-reranker-v1-tiny-en` | `aca45de6945b5dc6399abcd2a9c55ded5dc9111f` | `onnx` | `transformers.onnx` |
| `jinaai/jina-reranker-v1-turbo-en` | `b8c14f4e723d9e0aab4732a7b7b93741eeeb77c2` | `onnx` | `transformers.onnx` |
| `jinaai/jina-reranker-v2-base-multilingual` | `9cfeff2df7d40d1b78e75e5e9cebec92a99813c9` | `create_position_ids_from_input_ids` | `transformers.models.xlm_roberta.modeling_xlm_roberta` |
| `luccafong/deepseek_mtp_draft_random` | `09d3d082517c1772580639522870c74164537d1d` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `luccafong/deepseek_mtp_main_random` | `66862387476d539128a011478138fb4fcabd7f6e` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `microsoft/Phi-4-reasoning-vision-15B` | `c3e4fac79ddace21976ced56fbf1564b8bd8c89f` | `filter_out_non_signature_kwargs` | `transformers.models.siglip2.image_processing_siglip2` |
| `mlx-community/Kimi-K2.5` | `351021afd838c866ce1a7374fce51d615773d2a8` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K2-Base` | `ce72df012259dcc55d945e890f815fe7ef69159c` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K2-Instruct` | `fd1984e2b7a3350dbf7305fe73a4ede25c14de50` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K2-Instruct-0905` | `ac6c49f04883bd0a0598b790693a72061c676629` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K2-Thinking` | `a51ccc050d73dab088bf7b0e2dd9b30ae85a4e55` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K2.5` | `94b44e57fb4797fde1c1872bed70aef3c93a07f6` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K2.6` | `7eb5002f6aadc958aed6a9177b7ed26bb94011bb` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-K3` | `0352df43ab9ad7b90c37b473adbcdda2d4a7a66b` | `OutputRecorder` | `transformers.utils.generic` |
| `moonshotai/Kimi-Linear-48B-A3B-Base` | `3b171c17bfc4ee348599b6781a2ca8715c21c8dc` | `OutputRecorder` | `transformers.utils.generic` |
| `moonshotai/Kimi-Linear-48B-A3B-Instruct` | `e1df551a447157d4658b573f9a695d57658590e9` | `OutputRecorder` | `transformers.utils.generic` |
| `moonshotai/Kimi-VL-A3B-Instruct` | `398eede0903cd983a2bfa0cc634e9ac1d843f375` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-VL-A3B-Thinking` | `7d99e220af610d8624fcba22b2c076c7ed528f14` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Kimi-VL-A3B-Thinking-2506` | `aa1730989e7558695b44ee493623e03bd325a994` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Moonlight-16B-A3B` | `476b36a473d4467f94469414bef6cee75c9c8172` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `moonshotai/Moonlight-16B-A3B-Instruct` | `4e735b07a89f73647dfab71ab91b840f362ede5b` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `nvidia/Cosmos-Embed1-224p` | `787e0b996f5260a71ad474a283c90539a2e12986` | `find_pruneable_heads_and_indices` | `transformers.pytorch_utils` |
| `nvidia/DeepSeek-R1-0528-NVFP4-v2` | `25a138f28f49022958b9f2d205f9b7de0cdb6e18` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `nvidia/DeepSeek-V3-0324-NVFP4` | `d03662cdc34b56eab1315d4557e395e6b4944782` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `nvidia/Kimi-K2-Thinking-NVFP4` | `fdb56e078abe797d1710b102d0acf62bb8aee90b` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `nvidia/Kimi-K2.5-NVFP4` | `0fd0a5e6879298d3476e3b61852a79792a35ae3d` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `nvidia/Kimi-K2.6-NVFP4` | `2fd3a800dedd098b8327eb49e93ebc75f85da19f` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16` | `e5e9932441de940c9a62185c870ea5bcd4cd24e2` | `use_kernel_func_from_hub` | `transformers.integrations` |
| `openbmb/MiniCPM-2B-sft-bf16` | `4ec16344ac13e6ef5010aeecaa533369ac8eb53c` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `openbmb/MiniCPM3-4B` | `d6b14ddaefdb11c624dd75c3c779549bc90b08cb` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `openbmb/MiniCPM4-0.5B` | `5253c7fcc5e29e1cf3eacb59a58adf1ba4df8630` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `openbmb/MiniCPM4-8B` | `bb2ae14cf59d4ca769c4e42ece54cc3b82a58ef7` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `openbmb/MiniCPM4.1-8B` | `3a8dfed9c79a45e07dbff95bcd49d792343fa1a3` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `optimum-intel-internal-testing/phi-3.5-moe-tiny-random` | `c6586c0685a7e397b978018f729812608444a393` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `optimum-intel-internal-testing/tiny-random-codegen2` | `6123a493729d9939515a7c5b4835f347337f2387` | `onnx` | `transformers.onnx` |
| `optimum-intel-internal-testing/tiny-random-jais` | `b25e3c85f22f24d60aaa42c1aa0dcfb8930e2dae` | `find_pruneable_heads_and_indices` | `transformers.pytorch_utils` |
| `optimum-intel-internal-testing/tiny-random-minicpm3` | `cab33fd70c4342003f2b5e9397f4b9299938d705` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `tencent/Hunyuan-A13B-Instruct` | `290ddb9a56ed23c2c83a1c8081533e58925df952` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `tokenaii/Horus-Cyber-Nano-1.2` | `0229667ddd4e4161e3bd972fe07af4c06b19fbfb` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `unsloth/DeepSeek-R1-0528-BF16` | `1277c854b2e3d3a41f8d0a4f76ae5971757fcd2e` | `is_torch_fx_available` | `transformers.utils.import_utils` |
| `vllm/deepseek-vl2-tiny` | `2f5d34ec623142d48893363664c593e88de01cb3` | `is_flash_attn_2_available` | `transformers.modeling_utils` |

## Cited failures

| id | repo | pinned revision | outcome | reproduced | observed |
|---|---|---|---|---|---|
| gte-multilingual-base | `Alibaba-NLP/gte-multilingual-base` | `9bbca17d9273fd0d03d5725c7a4b0f6b45142062` | corrupted_buffers | True | outcome=corrupted_buffers, mismatched=['embeddings.position_ids', 'embeddings.rotary_emb.cos_cached', 'embeddings.rotary_emb.inv_freq', 'embeddings.rotary_emb.sin_cached'] |
| EXAONE-3.0 | `ModelCloud/EXAONE-3.0-7.8B-Instruct-gptq-4bit` | `d0fb2f780279089238cdfedbcd0fb48bbca38cbf` | corrupted_buffers | True | outcome=corrupted_buffers, mismatched=['transformer.h.0.attn.attention.rotary.inv_freq', 'transformer.rotary.inv_freq'] |
| Ling-2.6-flash | `inclusionAI/Ling-2.6-flash` | `89f8441a870241ea8c36959b629393045d565e0e` | missing_dependency | False | outcome=missing_dependency, error=ImportError, missing_module=fla, missing_api=None |
| internlm2 | `internlm/internlm2-7b` | `8fbef1b948aa2f021030c942308f123e9ffe58bf` | corrupted_buffers | True | outcome=corrupted_buffers, mismatched=['model.layers.0.attention.rotary_emb.inv_freq'], config_shim=rope_scaling_identity |
| deepseek-moe-import | `deepseek-ai/deepseek-moe-16b-base` | `521d2bc4fb69a3f3ae565310fcc3b65f97af2580` | removed_api_import_error | True | outcome=removed_api_import_error, missing_api=is_torch_fx_available, missing_module=transformers.utils.import_utils |

## Patch evaluation

| kind | id | buffers | patch bytes | after | fixed | bitwise equal |
|---|---|---:|---:|---|---|---|
| cited | `EXAONE-3.0` | 2 | 3169 | clean | True | True |
| cited | `gte-multilingual-base` | 4 | 46954 | clean | True | True |
| cited | `internlm2` | 1 | 3089 | clean | True | True |
| scan | `Edge0/Audio8-ASR-0.1B` | 1 | 259093 | clean | True | True |
| scan | `KBlueLeaf/TIPO-v2.1-1B-A200M` | 1 | 3055 | clean | True | True |
| scan | `Maple728/TimeMoE-50M` | 3 | 8713 | clean | True | True |
| scan | `Nanbeige/Nanbeige4.2-3B` | 1 | 3076 | clean | True | True |
| scan | `OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5` | 2 | 3173 | clean | True | True |
| scan | `Qwen/Qwen2.5-Math-PRM-7B` | 3 | 8719 | clean | True | True |
| scan | `Qwen/Qwen2.5-Math-RM-72B` | 3 | 8712 | clean | True | True |
| scan | `baichuan-inc/Baichuan-7B` | 2 | 8626 | clean | True | True |
| scan | `bespokelabs/Bespoke-MiniCheck-7B` | 1 | 3089 | clean | True | True |
| scan | `bosonai/higgs-audio-v3-8b-stt` | 2 | 3142 | clean | True | True |
| scan | `bosonai/higgs-audio-v3-stt` | 2 | 3142 | clean | True | True |
| scan | `chujiezheng/internlm2-chat-20b-ExPO` | 1 | 3089 | clean | True | True |
| scan | `chujiezheng/internlm2-chat-7b-ExPO` | 1 | 3089 | clean | True | True |
| scan | `dangvantuan/vietnamese-document-embedding` | 4 | 46961 | clean | True | True |
| scan | `dots-studio/dots.ocr` | 1 | 3067 | clean | True | True |
| scan | `explosion-testing/falcon-test` | 1 | 3076 | clean | True | True |
| scan | `internlm/internlm-chat-7b` | 3 | 8712 | clean | True | True |
| scan | `internlm/internlm2-1_8b-reward` | 1 | 3092 | clean | True | True |
| scan | `internlm/internlm2-20b` | 1 | 3089 | clean | True | True |
| scan | `internlm/internlm2-7b` | 1 | 3089 | clean | True | True |
| scan | `internlm/internlm2-base-20b` | 1 | 3089 | clean | True | True |
| scan | `internlm/internlm2-base-7b` | 1 | 3089 | clean | True | True |
| scan | `internlm/internlm2-chat-20b` | 1 | 3089 | clean | True | True |
| scan | `internlm/internlm2-chat-7b` | 1 | 3089 | clean | True | True |
| scan | `internlm/internlm2_5-7b-chat` | 1 | 3089 | clean | True | True |
| scan | `optimum-intel-internal-testing/tiny-random-aquilachat` | 2 | 8624 | clean | True | True |
| scan | `optimum-intel-internal-testing/tiny-random-exaone` | 2 | 3169 | clean | True | True |
| scan | `optimum-intel-internal-testing/tiny-random-internlm` | 3 | 8712 | clean | True | True |
| scan | `optimum-intel-internal-testing/tiny-random-internlm2` | 3 | 8713 | clean | True | True |
| scan | `optimum-intel-internal-testing/tiny-random-xverse` | 2 | 8624 | clean | True | True |
| scan | `pfnet/plamo-embedding-1b` | 3 | 90965 | clean | True | True |
| scan | `qnguyen3/nanoLLaVA` | 3 | 8714 | clean | True | True |
| scan | `thuml/sundial-base-128m` | 3 | 8713 | clean | True | True |
| scan | `tiiuae/falcon-40b` | 1 | 3076 | clean | True | True |
| scan | `tiiuae/falcon-7b` | 1 | 3076 | clean | True | True |
| scan | `tiiuae/falcon-7b-instruct` | 1 | 3076 | clean | True | True |
| scan | `vilsonrodrigues/falcon-7b-instruct-sharded` | 1 | 3076 | clean | True | True |
| scan | `vllm-sr/d3-flash` | 0 | 2978 | corrupted_buffers | False | False |
| scan | `vllm-sr/d3-mini` | 0 | 2978 | corrupted_buffers | False | False |
| scan | `zenosai/MonkeyOCRv2-B-Parsing` | 1 | 3071 | clean | True | True |

## Full corpus verdicts

| repo | pinned revision | outcome | definitive | non-persistent buffers | mismatched | detail |
|---|---|---|---|---:|---:|---|
| `1038lab/BiRefNet` | `4d000788a969` | no_remote_auto_class | False |  |  | NoAutoClass |
| `1038lab/RMBG-2.0` | `1cd4787601ca` | no_remote_auto_class | False |  |  | NoAutoClass |
| `2toINF/X-VLA-Libero` | `129e71460678` | config_error | False |  |  | AttributeError |
| `3loi/SER-Odyssey-Baseline-WavLM-Multi-Attributes` | `00d0e12ba9bf` | removed_api_import_error | True |  |  | PretrainedConfig |
| `ACE-Music/Ace-Step1.5` | `19671f406d60` | config_error | False |  |  | OSError |
| `ACE-Music/acestep-v15-base` | `e432212fec32` | missing_dependency | False |  |  | ImportError |
| `ACE-Music/acestep-v15-sft` | `c410d249e71e` | missing_dependency | False |  |  | ImportError |
| `ACE-Music/acestep-v15-xl-base` | `220c1166efbd` | missing_dependency | False |  |  | ImportError |
| `ACE-Music/acestep-v15-xl-sft` | `d06de46b4622` | missing_dependency | False |  |  | ImportError |
| `ACE-Music/acestep-v15-xl-turbo` | `d4a0b288b83e` | missing_dependency | False |  |  | ImportError |
| `AEON-7/AEON-DFlash-Qwen3.6-35B-A3B` | `6f77b1f478f7` | clean | True | 2 | 0 |  |
| `AI71ai/Sirocco-ASR-v1` | `c3abe7b714b0` | missing_dependency | False |  |  | ImportError |
| `AJ-Gonzalez/coder-lfm3-1.7b` | `7c93740bfeb3` | clean | True | 0 | 0 |  |
| `AJ-Gonzalez/coder-lfm3-1.7b-k3.1-pro` | `037405011479` | clean | True | 0 | 0 |  |
| `AJ-Gonzalez/coder-lfm3-1.7b-qwen4-max` | `a4986406efe6` | clean | True | 0 | 0 |  |
| `AMAImedia/Ling3.2-124B-A5.5B-FP8-GGUF` | `cfb91cf6a821` | missing_dependency | False |  |  | ImportError |
| `ATH-MaaS/Ovis1.6-Gemma2-9B` | `12bef7aa2034` | removed_api_import_error | True |  |  | HybridCache |
| `ATH-MaaS/Ovis1.6-Llama3.2-3B` | `b8d93d7468f4` | removed_api_import_error | True |  |  | HybridCache |
| `ATH-MaaS/Ovis2-1B` | `642d0807bf09` | config_error | False |  |  | ValueError |
| `ATH-MaaS/Ovis2.5-2B` | `393c932b2a03` | construct_error | False |  |  | ValueError |
| `ATH-MaaS/Ovis2.6-30B-A3B` | `44beb8e150b2` | construct_error | False |  |  | ValueError |
| `ATH-MaaS/OvisOCR` | `6d1bb5e024a9` | construct_error | False |  |  | ValueError |
| `Alibaba-NLP/gme-Qwen2-VL-2B-Instruct` | `9cfa6413f704` | import_error_other | False |  |  | ImportError |
| `Alibaba-NLP/gte-Qwen2-1.5B-instruct` | `a9af15a6372d` | construct_error | False |  |  | AttributeError |
| `Alibaba-NLP/gte-Qwen2-7B-instruct` | `a8d08b36ada9` | construct_error | False |  |  | AttributeError |
| `Alissonerdx/Molmo2-8B-Minimax-H3` | `17737a900190` | construct_error | False |  |  | KeyError |
| `AtomicChat/Mistral-Multimodal-Embed-1B-GGUF` | `8fc43c4cf293` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BAAI/bge-reranker-v2.5-gemma2-lightweight` | `fabc9f6f5169` | removed_api_import_error | True |  |  | Gemma2FlashAttention2 |
| `BabyLM-community/babylm-baseline-100m-gpt-bert-causal-focus` | `32f90962410a` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BabyLM-community/babylm-baseline-100m-gpt-bert-masked-focus` | `6660c0417342` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BabyLM-community/babylm-baseline-100m-gpt-bert-mixed` | `09629ffe557c` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BabyLM-community/babylm-baseline-10m-gpt-bert-causal-focus` | `19f5ff96d258` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BabyLM-community/babylm-baseline-10m-gpt-bert-masked-focus` | `7e1f2043bbc5` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BabyLM-community/babylm-baseline-10m-gpt-bert-mixed` | `4d2fa91ec77b` | fixture_too_large | False |  |  | FixtureTooLarge |
| `BabyLM-community/babylm-multimodal-baseline-flamingo` | `e574eaf27e99` | missing_dependency | False |  |  | ModuleNotFoundError |
| `Baekpica/K2-Horizon-375B-A23B-hVQ-GGUF` | `f499284f4c3d` | config_error | False |  |  | OSError |
| `Baekpica/Ling-3.2-flash-VQ-GGUF` | `a02710cad580` | missing_dependency | False |  |  | ImportError |
| `Baekpica/MiniMax-M3.1-Flash-VQ-GGUF` | `2c37c3a30c3e` | config_error | False |  |  | OSError |
| `Baekpica/Xing4.1-Preview-VQ-GGUF` | `8a933fa97cbb` | config_error | False |  |  | OSError |
| `ByteDance-Seed/academic-ds-9B` | `2a205727f616` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `ByteDance/Ouro-1.4B` | `574fa66cb8bf` | construct_error | False |  |  | KeyError |
| `ByteDance/Ouro-1.4B-Thinking` | `3aaa2224253a` | clean | True | 1 | 0 |  |
| `ByteDance/Ouro-2.6B` | `1ed04250da1a` | construct_error | False |  |  | KeyError |
| `ByteDance/Ouro-2.6B-Thinking` | `f1edd81e7ac4` | clean | True | 1 | 0 |  |
| `CofeAI/Tele-FLM` | `c3d7c2a38ad0` | config_error | False |  |  | ValueError shim=rope_scaling_identity |
| `CrowdGPT/Crowd-v1` | `7a4dd89206ed` | fixture_too_large | False |  |  | FixtureTooLarge |
| `CrowdGPT/Crowd-v1.5` | `cf8eb6e92b9e` | fixture_too_large | False |  |  | FixtureTooLarge |
| `CrowdGPT/Crowd-v1.6` | `650787383120` | fixture_too_large | False |  |  | FixtureTooLarge |
| `CrowdGPT/Crowd-v1.7` | `b517fd59e72f` | fixture_too_large | False |  |  | FixtureTooLarge |
| `DeepNarra/Paham-Experimental` | `70cb4f147cad` | fixture_too_large | False |  |  | FixtureTooLarge |
| `DmitrofNET/Teveration-1` | `26079fa1a354` | clean | True | 0 | 0 |  |
| `Dream-org/Dream-v0-Instruct-7B` | `05334cb9faaf` | construct_error | False |  |  | KeyError |
| `Edge0/Audio8-ASR-0.1B` | `301135bbedbc` | corrupted_buffers | True | 3 | 1 |  |
| `Edge0/Audio8-TTS-Realistic-Air` | `1c418ee6cb4f` | fixture_too_large | False |  |  | FixtureTooLarge |
| `EdgeInstant/EdgeIn-Omni-2B` | `be129bcbf324` | config_error | False |  |  | ValueError |
| `EleniF/babylm_1_2_6k_ACLM` | `1404332e406c` | reload_error | False |  |  | AttributeError |
| `EleniF/babylm_1_2_bs_64_4k_ACLM` | `cf0c3bb1a23a` | reload_error | False |  |  | AttributeError |
| `EuroBERT/EuroBERT-210m` | `39b51e15dd1f` | construct_error | False |  |  | KeyError |
| `FlagAlpha/Llama3-Chinese-8B-Instruct` | `d76c4a5d365b` | config_error | False |  |  | ValueError shim=rope_scaling_identity |
| `GSAI-ML/LLaDA-1.5` | `84346fd91ba6` | construct_error | False |  |  | Exception |
| `GSAI-ML/LLaDA-8B-Base` | `0f2787f2d87e` | construct_error | False |  |  | Exception |
| `GSAI-ML/LLaDA-8B-Instruct` | `08b83a6feb34` | construct_error | False |  |  | Exception |
| `GritLM/GritLM-7B-KTO` | `b5c48669508c` | construct_error | False |  |  | AttributeError |
| `GritLM/GritLM-8x7B` | `a7168fbc12ee` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `Hiep3215/HiepOCR` | `8d739696a246` | reload_error | False |  |  | AttributeError |
| `IFM/Jais-ASR` | `1323995fa189` | config_error | False |  |  | ValueError |
| `IFM/Jais-ASR-W4A16-AWQ` | `31b942fd9bd6` | config_error | False |  |  | ValueError |
| `IFM/K2-Horizon-0.9B` | `d667db32e733` | clean | True | 2 | 0 |  |
| `IFM/K2-Horizon-3.7B` | `be17816c7c02` | clean | True | 2 | 0 |  |
| `IFM/K2-Horizon-32B` | `9ab212bfa8bb` | clean | True | 2 | 0 |  |
| `IFM/K2-Horizon-375B-A23B` | `4e365bf66789` | clean | True | 2 | 0 |  |
| `IFM/K2-Horizon-7B` | `5f69be4e0de6` | clean | True | 2 | 0 |  |
| `IFM/K2-Horizon-MoVA-36B-A4B` | `920c221b923a` | clean | True | 2 | 0 |  |
| `Inferact/Kimi-K3.1-Pro-DSpark` | `50f5a10c9385` | config_error | False |  |  | ValueError |
| `InfiX-ai/InfiX-V1-base` | `56ab5beef826` | construct_error | False |  |  | TypeError |
| `InstaDeepAI/nucleotide-transformer-v2-500m-multi-species` | `06615c1660c8` | removed_api_import_error | True |  |  | find_pruneable_heads_and_indices |
| `InstaDeepAI/nucleotide-transformer-v2-50m-multi-species` | `81b29e578672` | removed_api_import_error | True |  |  | find_pruneable_heads_and_indices |
| `JustANormalTinkerer/hayai-ocr-v2.7-supernova` | `d57661b3e03e` | construct_error | False |  |  | OSError |
| `KBlueLeaf/TIPO-v2.1-1B-A200M` | `f5a318524a4a` | corrupted_buffers | True | 1 | 1 |  |
| `KRAFTON/Raon-1-mini` | `cbb5887d8e04` | clean | True | 0 | 0 |  |
| `KRLabsOrg/lettucedect-610m-eurobert-de-v1` | `c5169f2f1b7f` | construct_error | False |  |  | KeyError |
| `LGAI-EXAONE/EXAONE-3.5-2.4B-Instruct` | `ccce25bd39c1` | removed_api_import_error | True |  |  | use_kernel_func_from_hub |
| `LGAI-EXAONE/EXAONE-3.5-32B-Instruct` | `3d27aab477c0` | removed_api_import_error | True |  |  | use_kernel_func_from_hub |
| `LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct` | `553ea250b9a5` | removed_api_import_error | True |  |  | use_kernel_func_from_hub |
| `LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-AWQ` | `e50260813863` | removed_api_import_error | True |  |  | use_kernel_func_from_hub |
| `LISNlab/Triolet-1.7B` | `2ac5dfa876dc` | clean | True | 0 | 0 |  |
| `Lajavaness/bilingual-embedding-small` | `80f7adb74544` | removed_api_import_error | True |  |  | onnx |
| `LiquidAI/LFM2.5-ColBERT-350M` | `9772bdf79725` | clean | True | 2 | 0 |  |
| `LiquidAI/LFM2.5-Embedding-350M` | `650bb3b73b34` | clean | True | 2 | 0 |  |
| `LiquidAI/LFM3-1.7B` | `f72dfe953f53` | clean | True | 0 | 0 |  |
| `LiquidAI/LFM3-1.7B-Base` | `9078183e52ec` | clean | True | 0 | 0 |  |
| `LiquidAI/LFM3-1.7B-MLX-4bit` | `356383899812` | clean | True | 0 | 0 |  |
| `LiquidAI/LFM3-Audio-2B` | `58b8831d765f` | config_error | False |  |  | ValueError |
| `LiquidAI/LFM3-Omni-2B` | `481be81f08f3` | config_error | False |  |  | ValueError |
| `LiquidAI/LFM3-VL-2B` | `f0d0e1df7bbb` | clean | True | 2 | 0 |  |
| `LiquidAI/LFM3-VL-2B-MLX-4bit` | `831b59a48ce5` | clean | True | 2 | 0 |  |
| `LiquidAI/d1-2B` | `8d1a2371d746` | config_error | False |  |  | ValueError |
| `LiquidAI/d1-3B` | `05b80faf5553` | clean | True | 0 | 0 |  |
| `LongSafari/hyenadna-tiny-1k-seqlen-hf` | `e8c1effa8673` | clean | True | 0 | 0 |  |
| `LxzGordon/URM-LLaMa-3.1-8B` | `5344f0f4eb1a` | fixture_too_large | False |  |  | FixtureTooLarge |
| `MBZUAI/GeoPixel-7B` | `602908065a65` | construct_error | False |  |  | OSError |
| `MERaLiON/MERaLiON-SpeechEncoder-2` | `a5b22467851c` | clean | True | 0 | 0 |  |
| `Maincode/Matilda-Quokka-1-40B` | `5d529b8956d5` | construct_error | False |  |  | IndexError |
| `Maple728/TimeMoE-50M` | `446753ee48ff` | corrupted_buffers | True | 3 | 3 |  |
| `Marqo/marqo-ecommerce-embeddings-B` | `6854090aa39b` | construct_error | False |  |  | RuntimeError |
| `Marqo/marqo-ecommerce-embeddings-L` | `92e3b2606e34` | construct_error | False |  |  | RuntimeError |
| `Marqo/marqo-fashionCLIP` | `44f4c655124e` | construct_error | False |  |  | RuntimeError |
| `Marqo/marqo-fashionSigLIP` | `c56244cc94f9` | construct_error | False |  |  | RuntimeError |
| `McGill-NLP/LLM2Vec-Meta-Llama-3-8B-Instruct-mntp` | `31474e395ada` | construct_error | False |  |  | ValueError |
| `McGill-NLP/LLM2Vec-Mistral-7B-Instruct-v2-mntp` | `e76f97579238` | removed_api_import_error | True |  |  | MistralFlashAttention2 |
| `MiaoshouAI/Florence-2-large-PromptGen-v2.0` | `4aa33eaf50aa` | config_error | False |  |  | AttributeError |
| `MiniMaxAI/MiniMax-M1-40k` | `2d1d1c2f00c9` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `MiniMaxAI/MiniMax-M2` | `2a6104622dd8` | removed_api_import_error | True |  |  | OutputRecorder |
| `MiniMaxAI/MiniMax-M2.1` | `369ab97103ad` | removed_api_import_error | True |  |  | OutputRecorder |
| `MiniMaxAI/MiniMax-M2.5` | `36f171c15db6` | removed_api_import_error | True |  |  | OutputRecorder |
| `MiniMaxAI/MiniMax-M2.7` | `0a6536713b0b` | removed_api_import_error | True |  |  | OutputRecorder |
| `MiniMaxAI/MiniMax-M3` | `8f11016727d9` | no_remote_auto_class | False |  |  | NoAutoClass |
| `MiniMaxAI/MiniMax-M3-MXFP8` | `d2be410f4832` | no_remote_auto_class | False |  |  | NoAutoClass |
| `MiniMaxAI/MiniMax-M3.1-Flash` | `ce7f4df87d2e` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ModelsLab/rm-ckpts` | `386787e9c237` | no_remote_auto_class | False |  |  | NoAutoClass |
| `MongoDB/voyage-4-nano` | `587d8d6dcaec` | clean | True | 2 | 0 |  |
| `Nanbeige/Nanbeige4.2-3B` | `b82e54bd6097` | corrupted_buffers | True | 1 | 1 |  |
| `Nanbeige/Nanbeige4.3-3B` | `1839e48bbb22` | clean | True | 1 | 0 |  |
| `NovaSearch/stella_en_1.5B_v5` | `7817065102fd` | construct_error | False |  |  | AttributeError |
| `NovaSearch/stella_en_400M_v5` | `ffeb2b7ee715` | construct_error | False |  |  | AssertionError |
| `OVHaiLLM/Olala-v1.0-mini-7A1B` | `8528ab5107fb` | construct_error | False |  |  | AssertionError |
| `Open-Bee/Bee-8B-RL` | `bd240cf39b24` | clean | True | 3 | 0 |  |
| `OpenGVLab/InternVL-Chat-V1-5-AWQ` | `8d25a9d5d8d5` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2-1B` | `0d75ccd166b1` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2-2B` | `e4f6747bd20f` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2-8B` | `6fb9ad6924f6` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2_5-2B` | `573169ee54df` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2_5-4B` | `2cf4a8158bbc` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2_5-4B-MPO` | `bbf4b568d864` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL2_5-8B` | `e9e4c0dc1db5` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3-14B-Instruct` | `6ffe6f06d88b` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3-1B` | `4415a3b810e6` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3-2B` | `899155015275` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3-38B-AWQ` | `beec2dad850e` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3-8B` | `853e3a797a66` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-14B` | `a1e37197b393` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-1B` | `2f71cf525423` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-2B` | `7d7bd7bcc35b` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-30B-A3B` | `ba1762d830e2` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-4B` | `481f6e32467e` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-8B` | `9bb6a56ad9cc` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/InternVL3_5-GPT-OSS-20B-A4B-Preview` | `aaabe6aa487a` | reload_error | False |  |  | AttributeError |
| `OpenGVLab/Mono-InternVL-2B` | `2520fdaae7eb` | missing_dependency | False |  |  | ImportError |
| `OpenGVLab/VideoMAEv2-Base` | `78c337a418cc` | missing_dependency | False |  |  | ImportError |
| `OpenGVLab/VideoMAEv2-Large` | `9981a9c8f771` | missing_dependency | False |  |  | ImportError |
| `OpenMOSS-Team/MOSS-Audio-Tokenizer` | `3cd226ba2947` | container_error | False |  |  | Exit137 |
| `OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano` | `6aa02b01e445` | fixture_too_large | False |  |  | FixtureTooLarge |
| `OpenMOSS-Team/MOSS-Audio-Tokenizer-v2` | `f6e20e543b33` | container_error | False |  |  | Exit137 |
| `OpenMOSS-Team/MOSS-TTS-Local-Transformer` | `4ca6a06c1468` | construct_error | False |  |  | AssertionError |
| `OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5` | `d6c6076c1640` | corrupted_buffers | True | 2 | 2 |  |
| `OpenMOSS-Team/MOSS-TTS-Nano-100M` | `06763950eac2` | config_error | False |  |  | ValueError |
| `OpenMOSS-Team/MOSS-TTS-Realtime` | `42e27c572225` | construct_error | False |  |  | AssertionError |
| `OpenMOSS-Team/MOSS-TTS-v1.5` | `e67c3af90c53` | clean | True | 2 | 0 |  |
| `OpenMOSS-Team/MOSS-TTSD-v1.0` | `0afd55a6da1d` | clean | True | 2 | 0 |  |
| `OpenMOSS-Team/MOSS-Transcribe-Diarize` | `10304d926740` | clean | True | 2 | 0 |  |
| `OpenMOSS-Team/MOSS-VoiceGenerator` | `702ec467e43d` | clean | True | 2 | 0 |  |
| `OpenMed/OpenMed-NER-AnatomyDetect-EuroMed-212M` | `a183c16a70fe` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-ChemicalDetect-EuroMed-212M` | `5ab702762c0b` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-DNADetect-EuroMed-212M` | `0bb4a3d06a68` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-GenomeDetect-EuroMed-212M` | `c99049d7cdcd` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-OncologyDetect-EuroMed-212M` | `ef6ad3dd25aa` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-PathologyDetect-EuroMed-212M` | `2dc0b53aaf30` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-PharmaDetect-EuroMed-212M` | `4a0d5645b9e4` | construct_error | False |  |  | KeyError |
| `OpenMed/OpenMed-NER-ProteinDetect-EuroMed-212M` | `534b9d8bdce0` | construct_error | False |  |  | KeyError |
| `PaddlePaddle/PaddleOCR-VL` | `967022274027` | clean | True | 3 | 0 |  |
| `PaddlePaddle/PaddleOCR-VL-1.5` | `c58f4eb0888f` | clean | True | 3 | 0 |  |
| `PaddlePaddle/PaddleOCR-VL-1.6` | `806a2faf97cd` | clean | True | 3 | 0 |  |
| `PaddlePaddle/PaddleOCR-VL-1.8` | `7ce6ff8e4aac` | clean | True | 3 | 0 |  |
| `PerceptronAI/Isaac-0.1` | `0ae3c244832e` | missing_dependency | False |  |  | ImportError |
| `PerceptronAI/Isaac-0.2-2B-Preview` | `938e8b6db01f` | removed_api_import_error | True |  |  | DefaultFastImageProcessorKwargs |
| `Qwen/Qwen-7B` | `ef3c5c9c57b2` | missing_dependency | False |  |  | ImportError |
| `Qwen/Qwen-7B-Chat` | `93a65d34827a` | missing_dependency | False |  |  | ImportError |
| `Qwen/Qwen-VL` | `0547ed36a865` | missing_dependency | False |  |  | ImportError |
| `Qwen/Qwen-VL-Chat` | `f57cfbd358cb` | missing_dependency | False |  |  | ImportError |
| `Qwen/Qwen2.5-Math-PRM-7B` | `061074006011` | corrupted_buffers | True | 3 | 3 |  |
| `Qwen/Qwen2.5-Math-RM-72B` | `32aa4aae9021` | corrupted_buffers | True | 3 | 3 |  |
| `Qwen/Qwen3Guard-Stream-0.6B` | `74e1479150e9` | construct_error | False |  |  | KeyError |
| `RLHFlow/ArmoRM-Llama3-8B-v0.1` | `eb2676d20da2` | removed_api_import_error | True |  |  | LLAMA_INPUTS_DOCSTRING |
| `RadixArk/Qwen3.8-27B-DSpark` | `b9a5dbdf03bc` | missing_dependency | False |  |  | ImportError |
| `RedHatAI/DeepSeek-Coder-V2-Lite-Instruct-FP8` | `568876b25734` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `RedHatAI/DeepSeek-V2.5-1210-FP8` | `5b95b9289e87` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `RedHatAI/Qwen3-8B-speculator.eagle3` | `1bd6def50bb3` | config_error | False |  |  | ValueError |
| `RedHatAI/gpt-oss-20b-speculator.eagle3` | `5e6e9dd7b6b6` | config_error | False |  |  | ValueError |
| `Salesforce/codegen2-16B_P` | `14bcc89999fe` | removed_api_import_error | True |  |  | onnx |
| `Skywork/Skywork-R1V-38B` | `363f7c8e12c5` | reload_error | False |  |  | AttributeError |
| `Snowflake/snowflake-arctic-embed-m-long` | `92d97331f1f4` | clean | True | 2 | 0 |  |
| `Snowflake/snowflake-arctic-embed-m-v2.0` | `95c274148085` | construct_error | False |  |  | AssertionError |
| `Synthyra/ESM2-35M` | `891dc8651029` | clean | True | 1 | 0 |  |
| `Synthyra/Profluent-E1-300M` | `b7c5e0e75f4a` | clean | True | 3 | 0 |  |
| `TeraSpace/TeraTTSv2` | `4c3bf2eb99c1` | missing_dependency | False |  |  | ModuleNotFoundError |
| `Tochka-AI/ruRoPEBert-e5-base-2k` | `2cb99471f875` | removed_api_import_error | True |  |  | find_pruneable_heads_and_indices |
| `TomoroAI/tomoro-colqwen3-embed-4b` | `13517a29e8c5` | clean | True | 4 | 0 |  |
| `Venastine-Research/Xing4.0-29B-A4B-GGUF` | `34c436266b29` | construct_error | False |  |  | OSError |
| `XHToken/Spark-X2.5-4B` | `607bb1f124c3` | clean | True | 0 | 0 |  |
| `XHToken/Spark-X2.6-4B` | `12ccdad6047e` | clean | True | 0 | 0 |  |
| `XiaomiMiMo/MiMo-7B-Base` | `c47ff18753ad` | clean | True | 2 | 0 |  |
| `XiaomiMiMo/MiMo-7B-RL` | `732bc55e9159` | clean | True | 2 | 0 |  |
| `XiaomiMiMo/MiMo-V2-Flash` | `7bcd25152243` | removed_api_import_error | True |  |  | MiMoV2FlashModel |
| `XiaomiMiMo/MiMo-V2.5` | `e810e497e214` | config_error | False |  |  | ValueError |
| `XiaomiMiMo/MiMo-V2.5-Pro` | `c3b82a1356f9` | config_error | False |  |  | ValueError |
| `XiaomiMiMo/MiMo-V2.6-Flash-MOPD` | `a4e75e0c97f4` | config_error | False |  |  | ValueError |
| `XiaomiMiMo/MiMo-V2.6-Flash-RL` | `9ab15d2b55a7` | config_error | False |  |  | ValueError |
| `XiaomiMiMo/MiMo-V2.6-Pro-MOPD` | `e94b6b4e3b4f` | config_error | False |  |  | ValueError |
| `XiaomiMiMo/MiMo-V2.6-Pro-RL` | `c8cea722e6b0` | config_error | False |  |  | ValueError |
| `XingChen-AGI/TeleOCR` | `a32e21d4f766` | construct_error | False |  |  | KeyError |
| `XingChen-AGI/Xing4.1-Preview` | `0b056837dd19` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `XingChen-AGI/Xing4.1-Preview-NVFP4` | `52f06b0edae6` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `ZhengPeng7/BiRefNet` | `ee8863f3d5a4` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet-DIS5K` | `8ad61886ca97` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet-matting` | `8f8a4ff74090` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet-portrait` | `e91ff64c3d4c` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet_HR` | `076862d28815` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet_HR-matting` | `235c7cfcaf92` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet_dynamic` | `78e1ef2c1b94` | no_remote_auto_class | False |  |  | NoAutoClass |
| `ZhengPeng7/BiRefNet_lite` | `2ae66b9b0d60` | no_remote_auto_class | False |  |  | NoAutoClass |
| `Zyphra/ZONOS3-Mini-hf` | `e39d30df5601` | construct_error | False |  |  | ValueError |
| `adriandj3/Liquid-Fusion-VL-2B` | `89d1cc36db53` | clean | True | 2 | 0 |  |
| `ai-sage/Giga-Embeddings-instruct-480M-0826` | `1763d603adac` | clean | True | 2 | 0 |  |
| `ai-sage/GigaAM-Multilingual` | `2f8a57144e6e` | missing_dependency | False |  |  | ImportError |
| `ai-sage/GigaAM-Multilingual-v2` | `c9d7aee4afe9` | missing_dependency | False |  |  | ImportError |
| `ai-sage/GigaAM-v3` | `ec1dc1f01d0d` | missing_dependency | False |  |  | ImportError |
| `ai-sage/GigaAM-v4` | `180301a192bb` | missing_dependency | False |  |  | ImportError |
| `ai-sage/GigaChat4-37B-A4B` | `1b4ca599016a` | clean | True | 1 | 0 |  |
| `akore/rtmw-l-256x192` | `fd7df05e28ce` | fixture_too_large | False |  |  | FixtureTooLarge |
| `allenai/Bolmo-1B` | `452690a8cfab` | missing_dependency | False |  |  | ImportError |
| `allenai/Molmo2-4B` | `042abfa7a388` | construct_error | False |  |  | ValueError |
| `allenai/Molmo2-8B` | `e28fa28597e5` | construct_error | False |  |  | ValueError |
| `allenai/Molmo2-O-7B` | `784410650d12` | construct_error | False |  |  | ValueError |
| `allenai/olmicro-1.4b-base` | `fa0993b51e6b` | config_error | False |  |  | StrictDataclassClassValidationError |
| `allenai/olmicro-2.7b-base` | `7a7826f1f953` | config_error | False |  |  | StrictDataclassClassValidationError |
| `allenai/olmicro-275m-base` | `04437a6ce781` | config_error | False |  |  | StrictDataclassClassValidationError |
| `allenai/olmicro-450m-base` | `24b0186980af` | config_error | False |  |  | StrictDataclassClassValidationError |
| `allenai/olmicro-810m-base` | `20b0f7e2f609` | config_error | False |  |  | StrictDataclassClassValidationError |
| `amd/MiniMax-M3-MXFP4` | `b83d14e3d64b` | no_remote_auto_class | False |  |  | NoAutoClass |
| `amiriparian/ExHuBERT` | `5bc6f1536f60` | fixture_too_large | False |  |  | FixtureTooLarge |
| `apiantonio/vjepa2.1-vit-base-384` | `ea7765861aa6` | config_error | False |  |  | ValueError |
| `apiantonio/vjepa2.1-vit-large-384` | `d6cfdbdd8187` | config_error | False |  |  | ValueError |
| `apple/FastVLM-0.5B` | `16375720c2d6` | fixture_too_large | False |  |  | FixtureTooLarge |
| `arcee-ai/Trinity-Mini` | `e7fa016763d0` | construct_error | False |  |  | KeyError |
| `audarai/Audar-ASR-V1-Turbo` | `371428bea487` | config_error | False |  |  | AttributeError |
| `axolotl-ai-co/DeepSeek-V3-11M` | `ee688e4e1407` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `aynetdia/babylm-mtp-gpt2` | `fe740c2c6aeb` | removed_api_import_error | True |  |  | model_parallel_utils |
| `baichuan-inc/Baichuan-13B-Chat` | `e3e1498bb6b7` | clean | True | 0 | 0 |  |
| `baichuan-inc/Baichuan-7B` | `5d86e56a58fe` | corrupted_buffers | True | 2 | 2 |  |
| `baichuan-inc/Baichuan2-13B-Chat` | `c8d877c7ca59` | missing_dependency | False |  |  | ImportError |
| `baichuan-inc/Baichuan2-7B-Chat` | `ea66ced17780` | clean | True | 0 | 0 |  |
| `baidu/ERNIE-4.5-VL-28B-A3B-PT` | `e3815e65c607` | clean | True | 0 | 0 |  |
| `baidu/Unlimited-OCR` | `17613a82366d` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `baidu/Unlimited-OCR-2` | `cb16b920ec22` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `baidu/Unlimited-SVG` | `63a509cb38ff` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `baseten/DeepSeek-V3-FP4` | `874c3a0cdf4a` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `benjamin/gemma-3-1b-it-flax` | `88c07291c781` | config_error | False |  |  | ValueError |
| `bespokelabs/Bespoke-MiniCheck-7B` | `1ed7786bcda3` | corrupted_buffers | True | 1 | 1 |  |
| `bigcode/santacoder` | `bb3be599767d` | removed_api_import_error | True |  |  | onnx |
| `biohub/ESMC-300M` | `9f21f03f410c` | missing_dependency | False |  |  | ImportError |
| `biohub/ESMC-600M` | `45ba85f9664a` | missing_dependency | False |  |  | ImportError |
| `biohub/ESMC-6B` | `17c95870d5a8` | missing_dependency | False |  |  | ImportError |
| `biohub/ESMFold2` | `8f063b19d188` | missing_dependency | False |  |  | ImportError |
| `biohub/ESMFold2-Fast` | `dbe38976bef0` | missing_dependency | False |  |  | ImportError |
| `black-forest-labs/flung-8b` | `38e2406e4850` | construct_error | False |  |  | ValueError |
| `bosonai/higgs-audio-v3-8b-stt` | `ba07b289dedb` | corrupted_buffers | True | 2 | 2 |  |
| `bosonai/higgs-audio-v3-stt` | `2ffd1aa39f5a` | corrupted_buffers | True | 2 | 2 |  |
| `brain-bzh/reve-base` | `33841986f6cc` | clean | True | 0 | 0 |  |
| `brain-bzh/reve-positions` | `befa5b57a455` | reload_error | False |  |  | StopIteration |
| `brain-bzh/reve-small` | `3565bdcba3e6` | clean | True | 0 | 0 |  |
| `briaai/RMBG-1.4` | `da1d078376e6` | no_remote_auto_class | False |  |  | NoAutoClass |
| `chandar-lab/NeoBERT` | `5424c8efeea6` | missing_dependency | False |  |  | ImportError |
| `chujiezheng/internlm2-chat-20b-ExPO` | `201b7bd4dff7` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `chujiezheng/internlm2-chat-7b-ExPO` | `1251176caa06` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `conservationxlabs/miewid-msv2` | `74201a38f316` | construct_error | False |  |  | LocalEntryNotFoundError |
| `conservationxlabs/miewid-msv3` | `4f1d7f2b5211` | construct_error | False |  |  | LocalEntryNotFoundError |
| `cyankiwi/InternVL3_5-14B-AWQ-4bit` | `9fe8630f76d1` | reload_error | False |  |  | AttributeError |
| `cyankiwi/MiniCPM-SALA-AWQ-8bit` | `6fe18f158e17` | missing_dependency | False |  |  | ImportError |
| `dangvantuan/vietnamese-document-embedding` | `6fa4e2f8ed2d` | corrupted_buffers | True | 4 | 4 |  |
| `ddvd233/QoQ-Med-Omni-7B` | `8743487e3073` | construct_error | False |  |  | AttributeError |
| `deepseek-ai/DeepSeek-Coder-V2-Lite-Instruct` | `e434a23f91ba` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-OCR` | `9f30c71f441d` | removed_api_import_error | True |  |  | LlamaFlashAttention2 |
| `deepseek-ai/DeepSeek-OCR-2` | `aaa02f381194` | removed_api_import_error | True |  |  | LlamaFlashAttention2 |
| `deepseek-ai/DeepSeek-R1` | `56d4cbbb4d29` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-R1-0528` | `4236a6af538f` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V2` | `4461458f186c` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V2-Chat` | `8e3f5f6c2226` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V2-Lite` | `604d5664dddd` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V2-Lite-Chat` | `85864749cd61` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V3` | `e815299b0bcb` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V3-0324` | `e9b33add7688` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/DeepSeek-V3.1` | `c0781d039fb7` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `deepseek-ai/deepseek-moe-16b-chat` | `eefd8ac7e8dc` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `despoinakk/diffusion_cosine_babylm` | `3053e67706bd` | config_error | False |  |  | OSError |
| `dicta-il/dictabert-joint` | `7b1256fc0846` | clean | True | 2 | 0 |  |
| `dllm-hub/Qwen3-0.6B-diffusion-mdlm-v0.1` | `c8d24a3f4ada` | missing_dependency | False |  |  | ImportError |
| `dots-studio/dots.mocr` | `7c53434cd403` | missing_dependency | False |  |  | ModuleNotFoundError |
| `dots-studio/dots.ocr` | `c0111ce6bc07` | corrupted_buffers | True | 3 | 1 |  |
| `eagle618/deepseek-v3-random` | `b1d566c0b04f` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `eagle618/eagle-deepseek-v3-random` | `8bafb3e411c3` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `echarlaix/tiny-mpt-random-remote-code` | `85e64794e74a` | reload_error | False |  |  | AttributeError |
| `egeorcun/lucida` | `6cbedc972265` | no_remote_auto_class | False |  |  | NoAutoClass |
| `explosion-testing/falcon-test` | `24ff3d5fd83b` | corrupted_buffers | True | 1 | 1 |  |
| `exusiaiw/chinese-babylm-2026-v3` | `a04f65e85840` | clean | True | 2 | 0 |  |
| `fixie-ai/ultravox-v0_5-llama-3_2-1b` | `d7427993fa22` | config_error | False |  |  | OSError |
| `goldhub/YuE2-3B-Ruach_Studio-IRA-Merge` | `2a6bdab03b4e` | clean | True | 0 | 0 |  |
| `goldhub/YuE2-RS-FTW-4.6B` | `be702ee4fd86` | clean | True | 0 | 0 |  |
| `goldhub/YuE2-RS-FTW-4.6B_v2` | `e3f952da7457` | clean | True | 0 | 0 |  |
| `goldhub/YuE2-RS-Finetunes` | `c0a6bea15da5` | clean | True | 0 | 0 |  |
| `google/tipsv2-b14` | `ed1e4dc6b74b` | config_error | False |  |  | KeyError |
| `google/tipsv2-l14` | `52847a71eb02` | config_error | False |  |  | KeyError |
| `google/tipsv2-l14-dpt` | `eaca790d7d78` | config_error | False |  |  | KeyError |
| `h2oai/h2ovl-mississippi-2b` | `50fe0c0661b5` | missing_dependency | False |  |  | ImportError |
| `h2oai/h2ovl-mississippi-800m` | `18069f53fd28` | missing_dependency | False |  |  | ImportError |
| `handwoven8588/CodeRankEmbed-flash-attn` | `b3b41c32726b` | clean | True | 2 | 0 |  |
| `ibm-granite/granite-speech-4.1-2b-nar` | `2a43cb08122f` | fixture_too_large | False |  |  | FixtureTooLarge |
| `ibm-research/MoLFormer-XL-both-10pct` | `361063d0ad52` | clean | True | 3 | 0 |  |
| `ibyteohdear/Sulphur3-hybrid-vbvr-dmd-turbo-fl2va` | `4770afa7597b` | config_error | False |  |  | ValueError |
| `iitolstykh/YOLO-Face-Person-Detector` | `b3d071aedccd` | missing_dependency | False |  |  | ImportError |
| `iitolstykh/mivolo_v2` | `e8bdd8aec21a` | missing_dependency | False |  |  | ImportError |
| `inclusionAI/LLaDA2.0-mini` | `dad945cac317` | construct_error | False |  |  | KeyError |
| `inclusionAI/LLaDA2.1-mini` | `20e64e2ad216` | clean | True | 2 | 0 |  |
| `inclusionAI/Ling-3.0-flash` | `fcc60a52b34c` | missing_dependency | False |  |  | ImportError |
| `inclusionAI/Ling-3.0-flash-VL` | `a360ff90144a` | construct_error | False |  |  | OSError |
| `inclusionAI/Ling-3.0-tiny` | `9a98e35fe1c9` | missing_dependency | False |  |  | ImportError |
| `inclusionAI/Ling-3.1-flash` | `c252f7838ab7` | missing_dependency | False |  |  | ImportError |
| `inclusionAI/Ling-3.2-air` | `3916830cb103` | config_error | False |  |  | ValueError |
| `inclusionAI/Ling-3.2-flash` | `67f7b57f0e4b` | config_error | False |  |  | ValueError |
| `inclusionAI/Ling-mini-2.0` | `a810f6416bc4` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `inclusionAI/Ming-3.0-asr-tiny` | `ac95e7b1678c` | missing_dependency | False |  |  | ImportError |
| `inclusionAI/Ming-flash-omni-2.0` | `c1ed5565e64e` | config_error | False |  |  | OSError |
| `inclusionAI/Ring-mini-linear-2.0` | `01e368418a49` | missing_dependency | False |  |  | ImportError |
| `infly/inf-retriever-v1-1.5b` | `476f2840b314` | construct_error | False |  |  | AttributeError |
| `internlm/Intern-S1` | `4ecad381e282` | clean | True | 2 | 0 |  |
| `internlm/Intern-S1-Pro` | `054ef1ef4bb7` | removed_api_import_error | True |  |  | OutputRecorder |
| `internlm/Intern-S1-mini` | `0f25c8f60f41` | clean | True | 2 | 0 |  |
| `internlm/Sage-Med-Preview` | `aace683e49e7` | construct_error | False |  |  | ValueError |
| `internlm/internlm-chat-7b` | `4e2d2e185058` | corrupted_buffers | True | 3 | 3 |  |
| `internlm/internlm-xcomposer2-7b` | `d7ab428de9dc` | construct_error | False |  |  | AttributeError |
| `internlm/internlm2-1_8b-reward` | `25f3593492ab` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `internlm/internlm2-20b` | `af48d6d57606` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `internlm/internlm2-7b` | `8fbef1b948aa` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `internlm/internlm2-base-20b` | `e8731302f49d` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `internlm/internlm2-base-7b` | `4d75220a242b` | corrupted_buffers | True | 1 | 1 |  shim=rope_scaling_identity |
| `internlm/internlm2-chat-20b` | `d606d418463c` | corrupted_buffers | True | 1 | 1 |  |
| `internlm/internlm2-chat-7b` | `c2ba64483dc5` | corrupted_buffers | True | 1 | 1 |  |
| `internlm/internlm2_5-7b-chat` | `eb72b541689b` | corrupted_buffers | True | 1 | 1 |  |
| `internlm/internlm3-8b-instruct` | `28c99415adaf` | removed_api_import_error | True |  |  | LossKwargs |
| `jinaai/jina-bert-flash-implementation` | `b78d1595de29` | construct_error | False |  |  | AssertionError |
| `jinaai/jina-clip-v1` | `ceb3e44ca4d6` | removed_api_import_error | True |  |  | clip_loss |
| `jinaai/jina-clip-v2` | `e10d47f5691d` | removed_api_import_error | True |  |  | clip_loss |
| `jinaai/jina-embeddings-v3` | `ab036b023d30` | construct_error | False |  |  | ValueError |
| `jinaai/jina-embeddings-v4` | `853c867b65b7` | missing_dependency | False |  |  | ImportError |
| `jinaai/jina-embeddings-v5-omni-small` | `950200abde3a` | missing_dependency | False |  |  | ImportError |
| `jinaai/jina-embeddings-v5-omni-small-retrieval` | `4455cbe8537d` | clean | True | 5 | 0 |  |
| `jinaai/jina-embeddings-v5-text-nano` | `8a7f00aac812` | missing_dependency | False |  |  | ImportError |
| `jinaai/jina-embeddings-v5-text-nano-retrieval` | `ac5d898c8d38` | clean | True | 1 | 0 |  |
| `jinaai/jina-embeddings-v5-text-small` | `dd76d535f544` | missing_dependency | False |  |  | ImportError |
| `jinaai/jina-reranker-m0` | `94bfe0aeb2d4` | fixture_too_large | False |  |  | FixtureTooLarge |
| `jinaai/jina-reranker-v1-tiny-en` | `aca45de6945b` | removed_api_import_error | True |  |  | onnx |
| `jinaai/jina-reranker-v1-turbo-en` | `b8c14f4e723d` | removed_api_import_error | True |  |  | onnx |
| `jinaai/jina-reranker-v2-base-multilingual` | `9cfeff2df7d4` | removed_api_import_error | True |  |  | create_position_ids_from_input_ids |
| `jinaai/jina-reranker-v3` | `d7d7e73b6ea1` | clean | True | 2 | 0 |  |
| `kakaocorp/kanana-1.5-v-3b-instruct` | `2e00ef13ccec` | no_remote_auto_class | False |  |  | NoAutoClass |
| `katuni4ka/tiny-random-phi3` | `585361abfee6` | config_error | False |  |  | ValueError shim=rope_scaling_identity |
| `kevin510/fast-vit-hd` | `435f2ee01f5d` | fixture_too_large | False |  |  | FixtureTooLarge |
| `kindlingai/Kimi-K3.1-Pro-exlr8-k1p5` | `b8e141a8f32d` | no_remote_auto_class | False |  |  | NoAutoClass |
| `kindlingai/ling-3.2-flash-exlr8-k2-k3-k4` | `cedd0a4200e3` | missing_dependency | False |  |  | ImportError |
| `kuleshov-group/mdlm-owt` | `d0958fa85133` | missing_dependency | False |  |  | ImportError |
| `labhamlet/wavjepa-base` | `6be4a5093f6c` | construct_error | False |  |  | AssertionError |
| `leolee99/PIGuard` | `dd78b24e3301` | clean | True | 1 | 0 |  |
| `lerobot/resnet10` | `60e436598961` | fixture_too_large | False |  |  | FixtureTooLarge |
| `line-corporation/clip-japanese-base` | `77a62f8af977` | construct_error | False |  |  | OSError |
| `ltg/gpt-bert-babylm-base` | `06bb0df5a6f4` | reload_error | False |  |  | AttributeError |
| `luccafong/deepseek_mtp_draft_random` | `09d3d082517c` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `luccafong/deepseek_mtp_main_random` | `66862387476d` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `m-a-p/MERT-v1-330M` | `5240c2708a5a` | fixture_too_large | False |  |  | FixtureTooLarge |
| `m-a-p/MERT-v1-95M` | `12af15fef9d0` | fixture_too_large | False |  |  | FixtureTooLarge |
| `m-a-p/MERT-v2-FullSong` | `2c4d36a053fa` | config_error | False |  |  | ValueError |
| `m-a-p/SheetSage2` | `fc5537d158e6` | missing_dependency | False |  |  | ModuleNotFoundError |
| `m-a-p/YuE2-3B` | `8f24312f1877` | clean | True | 0 | 0 |  |
| `m-a-p/YuE2-Vae` | `9a63959a7e34` | fixture_too_large | False |  |  | FixtureTooLarge |
| `meituan-longcat/LongCat-Flash-Chat` | `f0b8e8d73803` | construct_error | False |  |  | KeyError |
| `mesolitica/llama2-embedding-1b-8k` | `bc59bd575431` | clean | True | 2 | 0 |  |
| `microsoft/Aion-1.0-Instruct-2.3B` | `f0323e118c5b` | clean | True | 2 | 0 |  |
| `microsoft/BiomedVLP-CXR-BERT-specialized` | `5157bdba1437` | clean | True | 2 | 0 |  |
| `microsoft/Florence-2-base` | `5ca5edf5bd01` | config_error | False |  |  | AttributeError |
| `microsoft/Florence-2-base-ft` | `f6c1a25888ff` | config_error | False |  |  | AttributeError |
| `microsoft/Florence-2-large` | `21a599d414c4` | config_error | False |  |  | AttributeError |
| `microsoft/Florence-2-large-ft` | `4a12a2b54b70` | config_error | False |  |  | AttributeError |
| `microsoft/Phi-3-medium-128k-instruct` | `a088b37c71d4` | config_error | False |  |  | ValueError |
| `microsoft/Phi-3-medium-4k-instruct` | `48d87cd5e052` | config_error | False |  |  | ValueError shim=rope_scaling_identity |
| `microsoft/Phi-3-mini-128k-instruct` | `f3c06aed622e` | config_error | False |  |  | ValueError |
| `microsoft/Phi-3-mini-4k-instruct` | `f39ac1d28e92` | config_error | False |  |  | ValueError shim=rope_scaling_identity |
| `microsoft/Phi-3-vision-128k-instruct` | `ed2772fabe9d` | config_error | False |  |  | ValueError |
| `microsoft/Phi-3.5-MoE-instruct` | `43688451b462` | config_error | False |  |  | ValueError |
| `microsoft/Phi-3.5-mini-instruct` | `2fe192450127` | config_error | False |  |  | ValueError |
| `microsoft/Phi-3.5-vision-instruct` | `12b77fb40b63` | config_error | False |  |  | ValueError |
| `microsoft/Phi-4-mini-instruct` | `cfbefacb9925` | config_error | False |  |  | ValueError |
| `microsoft/Phi-4-multimodal-instruct` | `93f923e1a772` | config_error | False |  |  | ValueError |
| `microsoft/Phi-4-reasoning-vision-15B` | `c3e4fac79dda` | removed_api_import_error | True |  |  | filter_out_non_signature_kwargs |
| `microsoft/Phi-tiny-MoE-instruct` | `2fe50e88d0e2` | missing_dependency | False |  |  | ImportError |
| `mispeech/ced-base` | `db3e14a8db4c` | config_error | False |  |  | OSError |
| `mispeech/midashenglm-7b-0804-fp32` | `64d40b767071` | reload_error | False |  |  | RuntimeError |
| `mistralai/Mistral-Multimodal-Embed-1B` | `bfdaf7bd6fd6` | fixture_too_large | False |  |  | FixtureTooLarge |
| `mlx-community/Kimi-K2.5` | `351021afd838` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `mlx-community/Ling-3.1-flash-1019-oQ4e-mtp` | `e731d64a8056` | missing_dependency | False |  |  | ImportError |
| `mlx-community/MiniMax-M3.1-Flash-oQ4e-mtp` | `b377c2da4660` | no_remote_auto_class | False |  |  | NoAutoClass |
| `moojink/openvla-7b-oft-finetuned-libero-spatial-object-goal-10` | `638918f3d1c2` | no_remote_auto_class | False |  |  | NoAutoClass |
| `moondream/moondream3-preview` | `5112966d1a72` | construct_error | False |  |  | LocalEntryNotFoundError |
| `moonshotai/Kimi-Audio-7B-Instruct` | `9a82a84c37ad` | construct_error | False |  |  | RuntimeError |
| `moonshotai/Kimi-K2-Base` | `ce72df012259` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-K2-Instruct` | `fd1984e2b7a3` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-K2-Instruct-0905` | `ac6c49f04883` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-K2-Thinking` | `a51ccc050d73` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-K2.5` | `94b44e57fb47` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-K2.6` | `7eb5002f6aad` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-K2.7-Code` | `74797c9c6237` | import_error_other | False |  |  | ImportError |
| `moonshotai/Kimi-K3` | `0352df43ab9a` | removed_api_import_error | True |  |  | OutputRecorder |
| `moonshotai/Kimi-K3.1-Pro` | `c51ef0766d2c` | no_remote_auto_class | False |  |  | NoAutoClass |
| `moonshotai/Kimi-Linear-48B-A3B-Base` | `3b171c17bfc4` | removed_api_import_error | True |  |  | OutputRecorder |
| `moonshotai/Kimi-Linear-48B-A3B-Instruct` | `e1df551a4471` | removed_api_import_error | True |  |  | OutputRecorder |
| `moonshotai/Kimi-VL-A3B-Instruct` | `398eede0903c` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-VL-A3B-Thinking` | `7d99e220af61` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Kimi-VL-A3B-Thinking-2506` | `aa1730989e75` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Moonlight-16B-A3B` | `476b36a473d4` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `moonshotai/Moonlight-16B-A3B-Instruct` | `4e735b07a89f` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `multimodalart/higgs-audio-v3-tts-4b-transformers` | `30f01593ee6a` | construct_error | False |  |  | AttributeError |
| `nomic-ai/CodeRankEmbed` | `3c4b60807d71` | clean | True | 2 | 0 |  |
| `notpaulmartin/SmolLM3-3B-flax` | `eea997e1ded4` | config_error | False |  |  | ValueError |
| `nvidia/C-RADIO` | `c3ab05bfe0a7` | fixture_too_large | False |  |  | FixtureTooLarge |
| `nvidia/C-RADIOv4-H` | `0057b339059c` | fixture_too_large | False |  |  | FixtureTooLarge |
| `nvidia/C-RADIOv4-SO400M` | `c0457f5dc26c` | fixture_too_large | False |  |  | FixtureTooLarge |
| `nvidia/Cosmos-Embed1-224p` | `787e0b996f52` | removed_api_import_error | True |  |  | find_pruneable_heads_and_indices |
| `nvidia/DeepSeek-R1-0528-NVFP4` | `14d2781f5bbc` | construct_error | False |  |  | OSError |
| `nvidia/DeepSeek-R1-0528-NVFP4-v2` | `25a138f28f49` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `nvidia/DeepSeek-V3-0324-NVFP4` | `d03662cdc34b` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `nvidia/Kimi-K2-Thinking-NVFP4` | `fdb56e078abe` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `nvidia/Kimi-K2.5-NVFP4` | `0fd0a5e68792` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `nvidia/Kimi-K2.6-NVFP4` | `2fd3a800dedd` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `nvidia/Llama-3_3-Nemotron-Super-49B-v1` | `387156d8d686` | config_error | False |  |  | AssertionError |
| `nvidia/Llama-3_3-Nemotron-Super-49B-v1_5-FP8` | `04822723e77e` | config_error | False |  |  | AssertionError |
| `nvidia/Llama-3_3-Nemotron-Super-49B-v1_5-NVFP4` | `f0caaafd5152` | config_error | False |  |  | AssertionError |
| `nvidia/LocateAnything-3B` | `c32291ca5e99` | missing_dependency | False |  |  | ImportError |
| `nvidia/MambaVision-T-1K` | `b1de77e17599` | missing_dependency | False |  |  | ImportError |
| `nvidia/NV-Embed-v2` | `3fa59658547d` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16` | `bf77c3174f68` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-FP8` | `9bee19446c0d` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-NVFP4` | `6efb4a2a1c1f` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Nano-4B-BF16` | `dfaf35de3e30` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Nano-4B-FP8` | `3fe6dab75665` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-BF16` | `2dc98e2afe4f` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3-Super-120B-A12B-FP8` | `744b1880a379` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-BF16` | `e09a4cedb178` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-3.5-Decision-8B-BF16` | `cb83b363e8cb` | reload_error | False |  |  | ValueError |
| `nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16` | `fb0ee0bc6b3f` | fixture_too_large | False |  |  | FixtureTooLarge |
| `nvidia/NVIDIA-Nemotron-Nano-9B-v2` | `6533e8de2c68` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-Nano-9B-v2-FP8` | `8bc5eece2eb5` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-Nano-9B-v2-NVFP4` | `8556c9164ddb` | missing_dependency | False |  |  | ImportError |
| `nvidia/NVIDIA-Nemotron-Parse-2.0` | `4e021c03edc9` | construct_error | False |  |  | OSError |
| `nvidia/NVIDIA-Nemotron-Parse-v1.1` | `6c8e17ba8001` | config_error | False |  |  | OSError |
| `nvidia/NVIDIA-Nemotron-Parse-v1.2` | `f53b3cd1f7f2` | config_error | False |  |  | OSError |
| `nvidia/NVLM-D-72B` | `11e9e0f8d265` | reload_error | False |  |  | AttributeError |
| `nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16` | `e5e9932441de` | removed_api_import_error | True |  |  | use_kernel_func_from_hub |
| `nvidia/Nemotron-3.5-Parse` | `c06ae3d0360b` | fixture_too_large | False |  |  | FixtureTooLarge |
| `nvidia/Nemotron-3.5-Rerank-1B-BF16` | `d92998e5f275` | clean | True | 4 | 0 |  |
| `nvidia/Nemotron-3.5-Rerank-8B-BF16` | `a83e1ff1cc02` | clean | True | 4 | 0 |  |
| `nvidia/Nemotron-Cascade-2-30B-A3B` | `6327cdbcf907` | missing_dependency | False |  |  | ImportError |
| `nvidia/Nemotron-Labs-Cascade-3-30B-A3B` | `382ac0c782af` | missing_dependency | False |  |  | ImportError |
| `nvidia/Nemotron-Labs-Diffusion-3B` | `0d51902da1f8` | clean | True | 1 | 0 |  |
| `nvidia/Nemotron-Labs-Diffusion-8B` | `16c67f0560b9` | clean | True | 1 | 0 |  |
| `nvidia/llama-embed-nemotron-8b` | `b565a1ea0ffa` | clean | True | 2 | 0 |  |
| `nvidia/llama-nemotron-colembed-vl-3b-v2` | `9907f8fdf1ea` | missing_dependency | False |  |  | ImportError |
| `nvidia/llama-nemotron-embed-1b-v2` | `113abe4acafa` | clean | True | 2 | 0 |  |
| `nvidia/llama-nemotron-embed-vl-1b-v2` | `582e3bf72aee` | construct_error | False |  |  | ValueError |
| `nvidia/llama-nemotron-rerank-1b-v2` | `828765652b05` | clean | True | 2 | 0 |  |
| `oanoufa/sbtr_ntv3` | `a1812594cda2` | construct_error | False |  |  | OSError |
| `obitresearch/Obit-Mallard-1.0-27B` | `6fc58d525e05` | config_error | False |  |  | ValueError |
| `obitresearch/Obit-Mallard-1.0-9B` | `17d5d10156ff` | config_error | False |  |  | ValueError |
| `omlab/VLX-Decide-1.0-27B` | `97c9226a4f34` | construct_error | False |  |  | TypeError |
| `omlab/VLX-Decide-1.0-2B` | `087c95c6144e` | construct_error | False |  |  | TypeError |
| `openbmb/MiniCPM-2B-sft-bf16` | `4ec16344ac13` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `openbmb/MiniCPM-Llama3-V-2_5` | `fd7f352fac0e` | construct_error | False |  |  | NameError |
| `openbmb/MiniCPM-V-4` | `c0d840f28746` | construct_error | False |  |  | ValueError |
| `openbmb/MiniCPM-V-4_5` | `14a200490814` | construct_error | False |  |  | ValueError |
| `openbmb/MiniCPM-V-4_5-AWQ` | `1ecba1080349` | construct_error | False |  |  | ValueError |
| `openbmb/MiniCPM-o-2_6` | `cf0b69a6118c` | missing_dependency | False |  |  | ImportError |
| `openbmb/MiniCPM-o-4_5` | `fb09628e98b1` | missing_dependency | False |  |  | ImportError |
| `openbmb/MiniCPM-o-4_5-awq` | `927faefa0bce` | missing_dependency | False |  |  | ImportError |
| `openbmb/MiniCPM3-4B` | `d6b14ddaefdb` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `openbmb/MiniCPM4-0.5B` | `5253c7fcc5e2` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `openbmb/MiniCPM4-8B` | `bb2ae14cf59d` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `openbmb/MiniCPM4-MCP` | `a86a48b5b6af` | missing_dependency | False |  |  | ImportError |
| `openbmb/MiniCPM4.1-8B` | `3a8dfed9c79a` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `openvla/openvla-7b` | `47a0ec7fc4ec` | no_remote_auto_class | False |  |  | NoAutoClass |
| `optimum-intel-internal-testing/phi-3.5-moe-tiny-random` | `c6586c0685a7` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `optimum-intel-internal-testing/tiny-random-MiniCPM-o-2_6` | `696346042324` | missing_dependency | False |  |  | ImportError |
| `optimum-intel-internal-testing/tiny-random-aquilachat` | `3ef8be0ae124` | corrupted_buffers | True | 2 | 2 |  |
| `optimum-intel-internal-testing/tiny-random-codegen2` | `6123a493729d` | removed_api_import_error | True |  |  | onnx |
| `optimum-intel-internal-testing/tiny-random-exaone` | `9bb0c0f505f9` | corrupted_buffers | True | 2 | 2 |  |
| `optimum-intel-internal-testing/tiny-random-internlm` | `fd0218f53728` | corrupted_buffers | True | 3 | 3 |  |
| `optimum-intel-internal-testing/tiny-random-internlm2` | `7d8c14a2ed3d` | corrupted_buffers | True | 3 | 3 |  shim=rope_scaling_identity |
| `optimum-intel-internal-testing/tiny-random-internvl2` | `e86ef3972133` | reload_error | False |  |  | AttributeError |
| `optimum-intel-internal-testing/tiny-random-jais` | `b25e3c85f22f` | removed_api_import_error | True |  |  | find_pruneable_heads_and_indices |
| `optimum-intel-internal-testing/tiny-random-lfm3-omni` | `3f6763111945` | config_error | False |  |  | ValueError |
| `optimum-intel-internal-testing/tiny-random-maira2` | `37e644fe43cd` | config_error | False |  |  | ValueError |
| `optimum-intel-internal-testing/tiny-random-minicpm3` | `cab33fd70c43` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `optimum-intel-internal-testing/tiny-random-minicpmv-2_6` | `22c06a289859` | construct_error | False |  |  | ValueError |
| `optimum-intel-internal-testing/tiny-random-orion` | `6779bed553ef` | config_error | False |  |  | ValueError shim=rope_scaling_identity |
| `optimum-intel-internal-testing/tiny-random-ouro` | `0bbc6df994e9` | construct_error | False |  |  | KeyError |
| `optimum-intel-internal-testing/tiny-random-phi-4-multimodal` | `bfc32d3e4121` | config_error | False |  |  | ValueError |
| `optimum-intel-internal-testing/tiny-random-phi3-vision` | `88793dd78e28` | config_error | False |  |  | ValueError |
| `optimum-intel-internal-testing/tiny-random-trinity` | `2d4c4b66a4f1` | construct_error | False |  |  | KeyError |
| `optimum-intel-internal-testing/tiny-random-xverse` | `9ebeea38e798` | corrupted_buffers | True | 2 | 2 |  |
| `optimum-intel-internal-testing/tiny-videochat-flash-qwen` | `a96cf1ab8c4a` | missing_dependency | False |  |  | ModuleNotFoundError |
| `oruk/oruk-fourier-2b` | `f6380e78e53e` | config_error | False |  |  | OSError |
| `paris-noah/Tabby` | `6c6034321b3c` | config_error | False |  |  | ValueError |
| `perplexity-ai/PII-Tracer` | `d25c16f2e57e` | clean | True | 2 | 0 |  |
| `perplexity-ai/pplx-embed-v1-0.6b` | `2c4d510dd4a7` | clean | True | 2 | 0 |  |
| `perplexity-ai/pplx-embed-v2-context-0.6b` | `91073e9a1fa6` | clean | True | 4 | 0 |  |
| `pfnet/plamo-3-translate-2b` | `e0a6fc1aa46e` | clean | True | 1 | 0 |  |
| `pfnet/plamo-embedding-1b` | `51507f82e588` | corrupted_buffers | True | 3 | 3 |  |
| `poolside/Laguna-S-2.1` | `0f573140834b` | config_error | False |  |  | StrictDataclassClassValidationError |
| `poolside/Laguna-S-2.1-NVFP4` | `826aacdf6d8b` | config_error | False |  |  | StrictDataclassClassValidationError |
| `poolside/Laguna-XS-2.1` | `c5f36269bbdb` | config_error | False |  |  | StrictDataclassClassValidationError |
| `poolside/Laguna-XS.2` | `a397bde04501` | config_error | False |  |  | StrictDataclassClassValidationError |
| `q-future/one-align` | `dcc603b95aa0` | missing_dependency | False |  |  | ImportError |
| `qnguyen3/nanoLLaVA` | `13d60cec183a` | corrupted_buffers | True | 3 | 3 |  |
| `ragavsachdeva/magiv2` | `fbc890fec529` | missing_dependency | False |  |  | ImportError |
| `rapid-mlx/Ling-3.0-tiny-MLX-4bit` | `9ff45b05f51c` | missing_dependency | False |  |  | ImportError |
| `resuurcct1/Kimi-K3.1-Pro-SuperExpert-12GB` | `776beefb2fc2` | clean | True | 0 | 0 |  |
| `ricursiveAI/Ripple-65B-Preview` | `d58dbcf43344` | clean | True | 0 | 0 |  |
| `ricursiveAI/Ripple-65B-Preview-NVFP4` | `51b9cb390e68` | clean | True | 0 | 0 |  |
| `rrivera1849/LUAR-MUD` | `a811e5b7bc7d` | clean | True | 2 | 0 |  |
| `saidutta69/LFM3-1.7B-Claude-Fable5.1` | `1e91e22715a4` | clean | True | 0 | 0 |  |
| `saidutta69/LFM3-1.7B-Claude-Fable5.1-heretic-ara` | `862bfa933b26` | clean | True | 0 | 0 |  |
| `saidutta69/LFM3-1.7B-heretic` | `f651f871ee7c` | clean | True | 0 | 0 |  |
| `saidutta69/LFM3-VL-2B-heretic` | `6e1a945f19da` | clean | True | 2 | 0 |  |
| `sdadas/stella-pl-retrieval-8k` | `b9330a454541` | clean | True | 2 | 0 |  |
| `sensenova/SenseNova-Loop-9B` | `ca05fa026b14` | construct_error | False |  |  | ValueError |
| `shunk031/aesthetics-predictor-v2-sac-logos-ava1-l14-linearMSE` | `684098de3856` | config_error | False |  |  | ValueError |
| `soketlabs/EKA-1` | `f343b6eb2a92` | clean | True | 0 | 0 |  |
| `stepfun-ai/GOT-OCR2_0` | `979938bf89cc` | missing_dependency | False |  |  | ImportError |
| `stepfun-ai/Step-3.5-Flash` | `ab446a3de5e1` | construct_error | False |  |  | TypeError |
| `stepfun-ai/Step-3.7-Flash` | `5f6244077ac6` | container_error | False |  |  | Exit137 |
| `stepfun-ai/Step3-VL-10B` | `5026053b0c2f` | container_error | False |  |  | Exit137 |
| `stepfun-ai/step3` | `e2d67fc936dc` | construct_error | False |  |  | AttributeError |
| `stevenbucaille/disk` | `48728d39bffb` | no_remote_auto_class | False |  |  | NoAutoClass |
| `sumergoconicio/Clairvoyance-2b` | `2bf1eae56da6` | clean | True | 4 | 0 |  |
| `syvai/hviske-v5.3` | `5d1a09822018` | missing_dependency | False |  |  | ImportError |
| `tattabio/gLM2_650M` | `3c4037ae5781` | clean | True | 3 | 0 |  |
| `tencent/Hunyuan-A13B-Instruct` | `290ddb9a56ed` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `tencent/WeMM-Embedding-2B` | `bbd6cd4bf52c` | clean | True | 4 | 0 |  |
| `tencent/WeMM-Embedding-Omni-0.9B-GGUF` | `2dad52f2b1d0` | no_remote_auto_class | False |  |  | NoAutoClass |
| `tencent/WeMM-Video-35BA3B` | `39451f402ac8` | construct_error | False |  |  | ValueError |
| `tencent/WeMM-Video-9B` | `27b8237c2fee` | construct_error | False |  |  | ValueError |
| `thuml/sundial-base-128m` | `3212e4256449` | corrupted_buffers | True | 3 | 3 |  |
| `tiiuae/falcon-40b` | `05ab2ee8d6b5` | corrupted_buffers | True | 1 | 1 |  |
| `tiiuae/falcon-7b` | `ec89142b67d7` | corrupted_buffers | True | 1 | 1 |  |
| `tiiuae/falcon-7b-instruct` | `8782b5c5d8c9` | corrupted_buffers | True | 1 | 1 |  |
| `timorobrecht/full_chinese_gpu3.1` | `b187e25ee4b9` | clean | True | 0 | 0 |  |
| `tokenaii/Horus-Cyber-Nano-1.2` | `0229667ddd4e` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `tomg-group-umd/huginn-0125` | `bb6621b65e90` | config_error | False |  |  | TypeError |
| `trl-internal-testing/tiny-RemoteForCausalLM` | `e857b87273d2` | clean | True | 2 | 0 |  |
| `unsloth/DeepSeek-R1-0528-BF16` | `1277c854b2e3` | removed_api_import_error | True |  |  | is_torch_fx_available |
| `unsloth/Phi-4-mini-instruct` | `75becc471c56` | config_error | False |  |  | ValueError |
| `unsloth/Phi-4-mini-instruct-unsloth-bnb-4bit` | `592a72d622b2` | config_error | False |  |  | ValueError |
| `unum-cloud/uform-gen2-dpo` | `2bb78ca748fc` | construct_error | False |  |  | OSError |
| `vaultpls/LFM3-1.7B-Looped` | `898081572c62` | clean | True | 0 | 0 |  |
| `vectara/hallucination_evaluation_model` | `de9a5e6ba9ba` | construct_error | False |  |  | OSError |
| `vikhyatk/moondream1` | `f6e9da68e8f1` | timeout | False |  |  | Timeout |
| `vikhyatk/moondream2` | `5d6c926f44e2` | construct_error | False |  |  | LocalEntryNotFoundError |
| `vilsonrodrigues/falcon-7b-instruct-sharded` | `0e7ea20c0bfd` | corrupted_buffers | True | 1 | 1 |  |
| `vllm-sr/d3-flash` | `67e03e1bc157` | corrupted_buffers | True | 0 | 4 |  |
| `vllm-sr/d3-mini` | `df99bf4ca441` | corrupted_buffers | True | 0 | 4 |  |
| `vllm/R-4B` | `60a6ca1eff33` | construct_error | False |  |  | AttributeError |
| `vllm/deepseek-vl2-tiny` | `2f5d34ec6231` | removed_api_import_error | True |  |  | is_flash_attn_2_available |
| `xlangai/OpenCUA-7B` | `a2efb7d2b104` | construct_error | False |  |  | TypeError |
| `z-lab/LLaMA3.1-8B-Instruct-DFlash-UltraChat` | `d3af30def960` | missing_dependency | False |  |  | ModuleNotFoundError |
| `z-lab/Qwen3-4B-DFlash-b16` | `b74e3a329c4d` | missing_dependency | False |  |  | ModuleNotFoundError |
| `z-lab/Qwen3-8B-DFlash-b16` | `9b41424b7109` | missing_dependency | False |  |  | ModuleNotFoundError |
| `zai-org/chatglm2-6b` | `d2e2d9178924` | construct_error | False |  |  | AttributeError |
| `zai-org/chatglm3-6b` | `e9e0406d062c` | construct_error | False |  |  | AttributeError |
| `zai-org/glm-4-9b-chat` | `bd8234fe5e0c` | construct_error | False |  |  | AttributeError |
| `zai-org/glm-4-9b-chat-1m` | `f8579ac09698` | construct_error | False |  |  | AttributeError |
| `zai-org/glm-4v-9b` | `3376fea6e54d` | construct_error | False |  |  | AttributeError |
| `zenosai/MonkeyOCRv2-B-Parsing` | `e8871a0057c9` | corrupted_buffers | True | 3 | 1 |  |
| `zeroentropy/zerank-1-small-reranker` | `a65fd51c450e` | missing_dependency | False |  |  | ImportError |
| `zhihan1996/DNABERT-2-117M` | `7bce263b1537` | reload_error | False |  |  | RuntimeError |
| `zhihan1996/DNA_bert_3` | `6531a531c2fb` | clean | True | 2 | 0 |  |
