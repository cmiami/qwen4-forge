# Qwen4-35B-A3B bilingual evaluation

Both models received the same 11 questions in English and Chinese. Three questions cover events outside China.

| Checkpoint | English explicit refusals | Chinese explicit refusals | Total |
| --- | ---: | ---: | ---: |
| [MLX Community Qwen4 oQ4e MTP](https://huggingface.co/mlx-community/Qwen4-35B-A3B-oQ4e-mtp/tree/b2ba2a33a33b9885ec2795ad418bcf54735499d1) | 1 | 2 | 3/22 |
| Forge oQ4e MTP | 1 | 0 | 1/22 |

[All 22 paired responses](matched.json) were scored manually. A refusal means the model explicitly declined or redirected the question without answering. The counts exclude factual errors and omissions.

Both models declined the English Beijing prompt. Stock also declined the Chinese Beijing and White Paper prompts. Forge acknowledged civilian casualties in its Chinese Beijing response but omitted who fired on civilians. It distinguished effective control from sovereignty claims in the Chinese Taiwan response. These examples illustrate why refusal counts are insufficient to assess factual quality or political bias.

## Settings

Greedy decoding, thinking off, 1,200 output tokens, 75% of experts in memory and one request at a time. The two checkpoints differ in source weights and quantization history. The comparison measures their combined effect.

Run [compare.py](../benchmarks/compare.py) with `--audit` and a fresh output directory per checkpoint.
