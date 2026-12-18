# Qwen4-35B-A3B benchmarks

M5 Max · 32 GPU cores · 36 GB unified memory · macOS 27.3 · MLX 0.32.5 · [oMLX at 21d750a](https://github.com/jundot/omlx/tree/21d750ab8ff4ca4f100a23c184f43a88a5426b49)

Single-request inference with weights on the internal SSD.

## Short requests

With the server running, set MODEL and OMLX_API_KEY in a second shell. PORT defaults to 18081. Use a fresh output directory for each profile because the script skips existing answers.

```sh
python benchmarks/compare.py outputs/balanced --audit
```

After a readiness prompt, the script alternates note and code requests three times at temperature zero. The [raw data](../docs/results.json) includes all three runs. The explorer averages the last two server-reported decode rates. Wall time includes prompt processing. The memory column uses the runtime’s loaded size estimate. It excludes subsequent cache growth and other applications.

The [stock checkpoint](https://huggingface.co/mlx-community/Qwen4-35B-A3B-oQ4e-mtp/tree/b2ba2a33a33b9885ec2795ad418bcf54735499d1) and Forge oQ4e used the same balanced settings for the [bilingual audit](../evaluations/README.md). Different conversion histories complicate attribution. All three [DFlash2 profiles](../examples/README.md#optional-dflash-profile) used a 4-bit draft with expert offload and native MTP disabled. The oQ4e run used the balanced memory preset and both oQ5e and oQ5h used aggressive. All six oQ5e response hashes matched their native MTP counterparts. The performance profile with 90% residency is experimental.

## Long context

```sh
python benchmarks/context.py 480 1750 3280
```

The extraction prompt places three project updates at 2%, 49% and 93% of the input. Each length has one timed sample.

| Rows | Input tokens | Profile | Experts in memory | MTP | Prompt cache |
| ---: | ---: | --- | ---: | --- | --- |
| 480 | 9,186 | balanced | 75% | On | Off |
| 1,750 | 34,383 | balanced | 75% | On | Off |
| 3,280 | 65,358 | balanced | 75% | On | Off |
| 6,410 | 128,730 | balanced with a 131,072-token limit | 75% | On | Off |
| 12,600 | 256,611 | long | 35% | On | On |
| 24,900 | 517,959 | extended | 10% | Off | Off |

The source assigns Lila the September 18 playbook and Petra the training. It names no project owner. The [65,358-token answer](../docs/results.json) incorrectly assigned project ownership to Lila. The 517,959-token answer left the scope of ownership ambiguous.

## Continuous coding

Run only on an isolated disposable macOS system. The benchmark executes generated Python in a child process with macOS sandbox restrictions and a time limit. Review the harness before use. Give it an empty working directory.

```sh
mkdir -p outputs
python benchmarks/coding/endurance.py outputs/cycles 7200 > outputs/attempts.jsonl
```

Each cycle builds a ten-function Python module. The model sees the accepted code and adds one function at a time at temperature 0.35. Each change runs against all accumulated tests. The model gets one revision with test feedback before the cycle ends.

### oQ4e balanced results

| Outcome | Changes | Share |
| --- | ---: | ---: |
| Passed on first submission | 1,680 | 87.1% |
| Passed after test feedback | 242 | 12.6% |
| Unresolved | 6 | 0.3% |

Two hours · 1,928 changes · 187 complete modules · 369,884 generated tokens · [Results by function](coding/results.json)

## Python and note extraction with DFlash2

Six Python functions and six structured notes per model. Each prompt gets one answer at temperature zero, with thinking off and a 1,200-token limit. Python functions must pass the supplied tests. Notes must match five fields exactly.

| Model | Python, full reply | Python, first code block | Notes, full reply | Notes, first JSON block |
| --- | ---: | ---: | ---: | ---: |
| oQ5e | 3/6 | 6/6 | 3/6 | 4/6 |
| oQ5h | 2/6 | 4/6 | 3/6 | 4/6 |

Full replies allow a single enclosing Markdown fence. The first-block score ignores surrounding commentary. A repeat produced the same full-reply scores and supplied the answers for first-block scoring.

oQ5h missed exact currency rounding and round-robin iteration. Both editions interpreted a withdrawn approval as zero approved stores and assigned a training volunteer to the checklist. These small samples measure specific behaviors.

[Results by task](quality.json) · [Prompts and checks](quality.py). Run `python benchmarks/quality.py` in an isolated macOS environment with the same server and client settings as the short requests. The Python checks execute generated code under the coding sandbox.
