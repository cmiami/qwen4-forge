from huggingface_hub import snapshot_download
from convert import verify_source
from pathlib import Path
import sys
source=Path(sys.argv[1])
snapshot_download('InterpreticAI/Qwen4-35B-A3B-Uncensored-v2',revision='b2dfaa338fb39f15fef27a000041596ce1e84223',local_dir=source,max_workers=3)
verify_source(source)
