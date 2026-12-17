# Measurement protocol

All timings come from one 36 GB M5 Max with 32 GPU cores running macOS 27.3, MLX 0.32.5 and [oMLX at 21d750a](https://github.com/jundot/omlx/tree/21d750ab8ff4ca4f100a23c184f43a88a5426b49). Only one request ran at a time. Use an internal SSD for the serving directory to reproduce the disk offload setup. Keep the balanced memory guard enabled.

## Short requests

With the server running, set MODEL and OMLX_API_KEY in a second shell. PORT defaults to 18081. Use a fresh output directory for each profile because the script skips existing answers.

```sh
python benchmarks/compare.py outputs/balanced --audit
```

After a readiness prompt, the script alternates note and code requests three times at temperature zero. The [raw data](../docs/results.json) includes all three runs. The explorer averages the last two server-reported decode rates. Wall time includes prompt processing. The memory column uses the runtime’s loaded size estimate. It excludes subsequent cache growth and other applications. These tiny samples describe short requests and cannot predict repository-level success.

The [stock checkpoint](https://huggingface.co/mlx-community/Qwen4-35B-A3B-oQ4e-mtp/tree/b2ba2a33a33b9885ec2795ad418bcf54735499d1) and Forge oQ4e used the same balanced settings for the [bilingual audit](../evaluations/README.md). Different conversion histories complicate attribution. The [DFlash run](../examples/README.md) used a 4-bit draft and disabled both expert offload and native MTP. The performance profile with 90% residency is experimental.

## Long context

```sh
python benchmarks/context.py 480 1750 3280
```

Each prompt hides three facts among deterministic distractors at 2%, 49% and 93% of rows. Check that 17 sites were approved, 40 rejected, Lila owns the playbook due September 18, Petra owns training and launch remains open. No project owner is named. At 65,358 tokens the model promoted Lila to project owner. Review the actual outputs before trusting extracted assignments.

The first four runs used 75% expert residency with MTP enabled and prompt caching disabled. For the 6,410-row run raise the context ceiling to 131,072. For 12,600 rows use the long profile with 35% residency, native MTP and caching enabled. At 256,611 tokens the first token took 274 seconds. The 128,730-token run took 70 seconds to first token. Doubling the input cost almost four times as much waiting in these configurations.

The 24,900-row stress test requires a 524,288 ceiling. At 517,959 input tokens with 35% residency, MTP and caching enabled, the memory guard stopped generation after 1,758 seconds. The extended profile succeeded with 10% residency, MTP off and caching disabled. It took 1,054 seconds to first token and 1,061 seconds overall. The answer preserved the numbers and dates but called Lila “the owner” without clarifying the scope of her responsibility. These probes test extraction at specific lengths. They do not measure general reasoning across an entire codebase.

## Continuous coding

Run only on an isolated disposable macOS system. The benchmark executes generated Python in a child process with macOS sandbox restrictions and a time limit. Review the harness before use. Give it an empty working directory.

```sh
mkdir -p outputs
python benchmarks/coding/endurance.py outputs/cycles 7200 > outputs/attempts.jsonl
```

Each cycle starts with an empty event-processing module. At temperature 0.35 the model adds one function per request and sees the previous accepted code. Each step runs all tests accumulated so far. One failed attempt gets a retry with test feedback. A second failure ends the cycle. The final function is layers. This measures repeated small changes and service stability over time. It does not test autonomous planning, git operations or a single conversation lasting two hours.

### oQ4e balanced results

The server handled 2,176 requests over 7,202.92 seconds and generated 369,884 tokens. Of 1,928 requested changes, 1,680 passed immediately (87.1%), 242 passed after one retry and six failed twice. The harness finished 187 full ten-function cycles, abandoned six and reached the time limit partway through the last one. The six persistent errors involved snapshot, inverse and layers. See [counts by function](coding/results.json).

These are repeated tasks with narrow test coverage. A passing function can still be incorrect on unseen inputs. Use independent tests, check the diff and checkpoint accepted changes.
