# Qwen4 Forge

A local Apple Silicon distribution of [InterpreticAI’s Qwen4-35B-A3B v2](https://huggingface.co/InterpreticAI/Qwen4-35B-A3B-Uncensored-v2), with vision weights, native multi-token prediction (MTP) and four mixed-precision editions. An independent community conversion of [Alibaba Qwen4](https://huggingface.co/Qwen/Qwen4-35B-A3B).

**[Download weights](https://github.com/cmiami/qwen4-forge/releases)** · [Benchmarks](https://cmiami.github.io/qwen4-forge/) · [Raw results](docs/results.json) · [Model card](MODEL_CARD.md) · [Rebuild](docs/BUILD.md) · [Bilingual evaluation](evaluations/README.md)

## Choosing an edition

Start with **oQ4e** on a 36 GB M5 Max. Try **oQ3h** if your editor, browser and containers need the extra memory. The higher precision formats are available for comparison. We have not established an accuracy ranking among them.

| Weights | Download | Loaded GB | Python tokens/s | Notes tokens/s |
| --- | ---: | ---: | ---: | ---: |
| [oQ3h](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ3h) | 30.86 GB | 13.96 | 63 | 54 |
| [oQ4e](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ4e) | 35.22 GB | 17.00 | 88 | 68 |
| [oQ4h](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ4h) | 35.21 GB | 17.00 | 58 | 51 |
| [oQ5e](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ5e) | 41.86 GB | 19.87 | 71 | 65 |
| oQ4e with [DFlash2](https://huggingface.co/incoai/Qwen4-35B-A3B-DFlash2) | +0.79 GB | 21.72 | 260 | 173 |

Measured on one 32-GPU-core M5 Max, 36 GB unified memory, macOS 27.3. Decode speeds are means of two warm runs after one initial run on each short prompt. Loaded GB comes from the server at load time. Prompt handling, the OS and other applications require additional memory. Numbers are workload-specific. The DFlash profile disables MTP and expert offload, so its speed reflects several simultaneous changes.

## Download and run

Use Python 3.12, uv, Git, full Xcode and its Metal toolchain. The pinned installer builds five native oMLX extensions in a new environment. Run from the repository root. The download script uses the checksums committed here, skips complete matching files on retry, and does not load model code.

```sh
git clone https://github.com/cmiami/qwen4-forge.git
cd qwen4-forge
./conversion/install.sh
source .forge/bin/activate
python conversion/download.py oQ4e downloads/Forge-oQ4e
```

Review the bundled tokenizer and processor Python code first. The server trusts model code and scans the model folder's parent directory. Use a dedicated parent containing only your verified checkpoints.

```sh
export OMLX_API_KEY="$(openssl rand -hex 32)"
export MODEL=Forge-oQ4e
python conversion/serve.py downloads/Forge-oQ4e --profile balanced
```

This starts a single-request OpenAI-compatible endpoint at `http://127.0.0.1:18081/v1`. Supply the same local key to your client. The model ID is the directory name. See [example requests](examples/README.md).

## What to expect

- **Everyday use.** The balanced profile keeps 75% of experts resident, uses the SSD for the n-gram table and sets a 65,536-token ceiling. Reserve space for output and tool definitions.
- **Long documents.** A 256,611-token synthetic extraction took 282 seconds and retrieved the requested details. At 517,959 tokens the first attempt hit the memory guard. The retry with `--profile extended` took 17 minutes 41 seconds. Use `--profile long` for up to 262,144 tokens. See the [evaluation notes](benchmarks/README.md).
- **Political questions.** We counted one explicit refusal in 22 prompts for Forge oQ4e and three for stock oQ4e. Responses included factual errors and omissions. The upstream name includes “Uncensored”. No guarantee of neutrality or refusal removal is implied.
- **Coding.** In a [two-hour workload](benchmarks/README.md#continuous-coding) of repeated Python tasks, 1,680 of 1,928 changes passed on the first try. Test feedback recovered 242 more. Six failed twice. Generated code should be reviewed before execution. See [the coding workload](benchmarks/coding/endurance.py).

## License and credit

[Apache 2.0](LICENSE) · [Notices](NOTICE). Credit to Qwen for the architecture and base weights, InterpreticAI for the upstream model edits, and [oMLX](https://github.com/jundot/omlx) for the quantizer and runtime. The DFlash draft is a separate upstream download. No private notes, application code, local sessions or credentials are required.
