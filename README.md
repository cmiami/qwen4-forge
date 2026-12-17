# Qwen4 Forge

Four Apple Silicon editions of [InterpreticAI’s Qwen4-35B-A3B v2](https://huggingface.co/InterpreticAI/Qwen4-35B-A3B-Uncensored-v2). Each includes vision weights and native multi-token prediction (MTP).

**[Download weights](https://github.com/cmiami/qwen4-forge/releases)** · [Interactive benchmarks](https://cmiami.github.io/qwen4-forge/) · [Model card](MODEL_CARD.md) · [Rebuild](docs/BUILD.md)

## Choosing an edition

Start with **oQ4e** on a 36 GB Mac. **oQ3h** saves about 3 GB of loaded memory. **oQ4e + DFlash2** was fastest on both short prompts. These tests don’t rank the editions by accuracy.

![On an M5 Max with 36 GB, oQ4e with DFlash2 generated 260.3 Python and 172.8 meeting-note tokens per second at 21.72 GB loaded. Native oQ4e MTP generated 87.6 and 67.9 at 17 GB.](docs/speed-memory.png)

Measured on a 32-GPU-core M5 Max with 36 GB of unified memory and macOS 27.3. Loaded memory excludes later peaks during generation.

## Download and run

[oQ3h · 30.86 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ3h) · [oQ4e · 35.22 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ4e) · [oQ4h · 35.21 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ4h) · [oQ5e · 41.86 GB](https://github.com/cmiami/qwen4-forge/releases/tag/v0.1.0-oQ5e)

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

The balanced profile allows 65,536 tokens including output and tool definitions. For the faster oQ4e configuration, follow the [DFlash2 setup](examples/README.md#optional-dflash-profile). The separate draft adds 0.79 GB to the download.

## Long context, coding and bilingual evaluation

![At 517,959 input tokens the first token took 17 minutes 34 seconds. Of 1,928 coding changes, 1,680 passed immediately, 242 passed on retry and six failed twice. Forge refused one of 22 prompts and stock refused three.](docs/context-coding-audit.png)

- **Context.** The first 517,959-token attempt hit the memory guard. The chart shows the successful retry with `--profile extended`. At 65,358 tokens the model incorrectly described a task owner as the project owner.
- **Coding.** The two-hour test repeated ten Python tasks with regression tests and one retry per change. It didn’t measure autonomous work on a full repository.
- **Bilingual evaluation.** Both models made factual errors. Fewer refusals don’t establish political neutrality.

[Methodology](benchmarks/README.md) · [Paired answers](evaluations/README.md) · [Timing data](docs/results.json) · [Coding results](benchmarks/coding/results.json)

## License and credit

[Apache 2.0](LICENSE) · [Notices](NOTICE). Credit to Qwen for the architecture and base weights, InterpreticAI for the upstream model edits, and [oMLX](https://github.com/jundot/omlx) for the quantizer and runtime. The DFlash draft is a separate upstream download. No private notes, application code, local sessions or credentials are required.
