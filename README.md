# Qwen4-35B-A3B for Apple Silicon

Five MLX quantizations of [InterpreticAI’s Qwen4-35B-A3B-Uncensored-v2](https://huggingface.co/InterpreticAI/Qwen4-35B-A3B-Uncensored-v2) with vision weights and native multi-token prediction (MTP).

**[Download weights](https://github.com/cmiami/qwen4-forge/releases)** · [Interactive benchmarks](https://cmiami.github.io/qwen4-forge/) · [Model card](MODEL_CARD.md) · [Convert from source](docs/BUILD.md)

## Performance on a 36 GB M5 Max

**oQ4e** loads in 17 GB. **oQ3h** saves 3 GB. With [DFlash2](examples/README.md#optional-dflash-profile), **oQ4e** averaged 260 tokens/s on the Python prompt at 21.72 GB and **oQ5e** averaged 232 tokens/s at 25.42 GB.

![On an M5 Max with 36 GB, oQ4e with DFlash2 generated 260.3 Python and 172.8 meeting-note tokens per second at 21.72 GB loaded. Native oQ4e MTP generated 87.6 and 67.9 at 17 GB.](docs/speed-memory.png)

Memory figures show model size at load time. Longer prompts need additional memory.

## Download and run

[oQ3h · 30.86 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ3h) · [oQ4e · 35.22 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ4e) · [oQ4h · 35.21 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ4h) · [oQ5e · 41.86 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ5e) · [oQ5h · 41.86 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ5h)

Requires Python 3.12, uv, Git, Xcode and the Metal toolchain.

```sh
git clone https://github.com/cmiami/qwen4-forge.git
cd qwen4-forge
./conversion/install.sh
source .forge/bin/activate
python conversion/download.py oQ4e downloads/Forge-oQ4e
```

The server executes the bundled tokenizer and processor code. Review those files before serving and keep only trusted models in `downloads/`.

```sh
export OMLX_API_KEY="$(openssl rand -hex 32)"
export MODEL=Forge-oQ4e
python conversion/serve.py downloads/Forge-oQ4e --profile balanced
```

Connect an OpenAI-compatible client to `http://127.0.0.1:18081/v1` with the same key and model ID. [Client examples](examples/README.md)

## Context windows

| Profile | Token limit | Use |
| --- | ---: | --- |
| `balanced` | 65,536 | Everyday coding and notes |
| `long` | 262,144 | Long documents |
| `extended` | 524,288 | Large document collections |

The limit includes input, tool definitions and output. At 517,959 input tokens, oQ4e returned a three-bullet summary in **17m 41s**.

## Benchmark results

![At 517,959 input tokens the first token took 17 minutes 34 seconds. Of 1,928 coding changes, 1,680 passed immediately, 242 passed after test feedback and six remained unresolved. Forge refused one of 22 prompts and stock refused three.](docs/context-coding-audit.png)

The coding benchmark repeats ten Python tasks with regression tests. The bilingual evaluation counts explicit refusals across 11 questions in English and Chinese. [Answer quality and limitations](evaluations/README.md)

[oQ5e vs oQ5h on Python and notes](benchmarks/README.md#python-and-note-extraction-with-dflash2) · [Methodology](benchmarks/README.md) · [Paired answers](evaluations/matched.json) · [Timing data](docs/results.json) · [Coding results](benchmarks/coding/results.json)

## License and credit

[Apache 2.0](LICENSE) · [Notices](NOTICE). [Qwen](https://huggingface.co/Qwen/Qwen4-35B-A3B) supplied the base model, InterpreticAI edited the weights, and [oMLX](https://github.com/jundot/omlx) provides quantization and inference.
