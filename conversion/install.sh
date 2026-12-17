#!/bin/zsh
# Run at the repository root with full Xcode, Metal Toolchain, uv and Git installed.
set -eu
dir=${1:-.forge}
[[ ! -e $dir ]] || { echo "Choose a new install directory" >&2; exit 1; }
uv venv --python 3.12 "$dir"
uv pip install --python "$dir/bin/python" -r conversion/requirements.lock
git clone --no-checkout --filter=blob:none https://github.com/jundot/omlx.git "$dir/src"
git -C "$dir/src" checkout --detach 21d750ab8ff4ca4f100a23c184f43a88a5426b49
CMAKE_BUILD_PARALLEL_LEVEL=3 OMLX_WITH_CUSTOM_KERNEL=1 uv build --wheel "$dir/src" -o "$dir/wheels"
uv pip install --python "$dir/bin/python" --no-deps "$dir"/wheels/omlx-*.whl
uv pip check --python "$dir/bin/python"
"$dir/bin/python" -c 'from omlx.custom_kernels import native_kernel_status; s=native_kernel_status(); print(s); assert s and all(x["available"] for x in s.values())'
