# Rebuild from the upstream checkpoint

Use an Apple Silicon Mac with macOS 15 or later, full Xcode, the Metal toolchain, Git, uv and Python 3.12. The verified hardware configuration is a 36 GB M5 Max running macOS 27.3. Reserve about 230 GB free for the source, a single edition and its distribution copy. Additional editions need more disk. Keep the source and scratch area on an external drive if needed.

Run the following from the checkout in a fresh directory. The installer compiles native extensions from a pinned oMLX commit. It does not change the system Python.

```sh
./conversion/install.sh
source .forge/bin/activate
python conversion/source.py source
mkdir -p outputs downloads
python conversion/convert.py source outputs/local-oQ4e oQ4e
python conversion/package.py outputs/local-oQ4e downloads/Forge-oQ4e
(cd downloads/Forge-oQ4e && shasum -a 256 -c SHA256SUMS)
```

The source script downloads about 114 GB. It checks SHA-256 digests for all tracked files. Review the Python tokenizer and processor files before using them. The converter and the server enable trusted model code. Use a dedicated download directory and only checkpoints you trust.

The converter streams layers, keeps vision and MTP tensors, and calibrates on the built-in oMLX corpus. The calibration cache belongs to one source and toolchain. To run a separate calibration choose a new path with `--calibration`. oQ3h, oQ4h and oQ5h enable trellis quantization. oQ5e uses the enhanced affine pipeline. Substitute the edition in all paths and in the final positional argument to convert.py.

Packaging preserves raw tensor values while splitting large weights into safetensors files below the GitHub asset size limit. It reads every output tensor back and compares its digest with the input. Checksums verify a particular distribution. Rebuilding on a different runtime or GPU may produce different bytes.

## Provenance

- [Qwen base](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [InterpreticAI source](https://huggingface.co/InterpreticAI/Qwen4-35B-A3B/tree/b2dfaa338fb39f15fef27a000041596ce1e84223)
- [oMLX source](https://github.com/jundot/omlx/tree/21d750ab8ff4ca4f100a23c184f43a88a5426b49)

Model weights are distributed with the Apache 2.0 license, a modification notice and upstream attribution. Runtime dependencies have separate licenses.
