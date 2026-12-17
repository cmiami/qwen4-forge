"""Replay synthetic extraction at one or more row counts on a local endpoint."""
import json, os, sys, time, urllib.error, urllib.request

def ask(n, prompt):
    port = int(os.environ.get("PORT", "18081"))
    data = dict(model=os.environ["MODEL"], messages=[dict(role="user", content=prompt)],
                temperature=0, max_tokens=320, reasoning_effort="off")
    req = urllib.request.Request(f"http://127.0.0.1:{port}/v1/chat/completions",
        json.dumps(data).encode(), {"Authorization": "Bearer "+os.environ["OMLX_API_KEY"],
                                   "Content-Type": "application/json"})
    start = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=7200) as response:
            result = json.load(response)
    except urllib.error.HTTPError as exc:
        result = {"error": exc.read().decode(errors="replace")[:1000], "status": exc.code}
    print(json.dumps(dict(rows=n, elapsed=time.monotonic()-start, response=result)), flush=True)
    if result.get("error") or not result.get("choices"):
        raise SystemExit(1)

import random
for n in map(int,sys.argv[1:] or ["480"]):
 if n < 4: raise ValueError("Choose at least four rows")
 rng=random.Random(42)
 rows=[f'Item {i}: {rng.choice(["Inventory","Pricing","Staffing","Returns"])} review, branch {rng.randrange(100,999)}. {rng.choice(["No changes","Pending review","No decision"])}.' for i in range(n)]
 for pct,s in [(2,'Project Cedar approved 17 sites. The 40-site plan was rejected.'),(49,'Cedar: Lila will deliver the playbook by September 18.'),(93,'Cedar: launch date remains open. Training is assigned to Petra.')]:rows[n*pct//100]=s
 ask(n,'Summarize only Project Cedar in 3 bullets. Include approved and rejected scope, owner, deliverable, deadline, training owner and launch date status.\n'+'\n'.join(rows))
