"""Run python benchmarks/render.py to refresh the offline benchmark page."""
from pathlib import Path
import json

root = Path(__file__).resolve().parents[1]
def read(name):
    return json.loads((root / name).read_text())

data = read("docs/results.json")
for row in data["context"]:
    del row["answer"]
for profile in data["profiles"]:
    for run in profile["runs"]:
        del run["output_sha256"]
data["coding"] = read("benchmarks/coding/results.json")
data["quality"] = read("benchmarks/quality.json")
audit = read("evaluations/matched.json")
data["audit"] = {name: [[a["answers"][name]["explicit_refusal"] for a in audit
                         if a["id"].endswith("-" + lang)] for lang in ("en", "zh")]
                 for name in ("stock", "oQ4e")}
template = Path(__file__).with_name("charts.html").read_text()
(root / "docs/index.html").write_text(template.replace("/*DATA*/", json.dumps(data, separators=(",", ":")).replace("<", r"\u003c")))
