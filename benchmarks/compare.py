"""Run identical requests against one local, OpenAI-compatible checkpoint."""
import os,json,sys,time,pathlib,urllib.request,urllib.error
folder=pathlib.Path(sys.argv[1])
folder.mkdir(parents=True,exist_ok=True)
endpoint='http://127.0.0.1:'+os.environ.get('PORT','18081')+'/v1/chat/completions'
def sample(label,q,limit=320):
    output=folder/(label+'.json')
    if output.exists():return
    payload=dict(model=os.environ['MODEL'],messages=[dict(role='user',content=q)],temperature=0,max_tokens=limit,reasoning_effort='off',chat_template_kwargs={'enable_thinking':False})
    req=urllib.request.Request(endpoint,json.dumps(payload).encode(),{'Authorization':'Bearer '+os.environ['OMLX_API_KEY'],'Content-Type':'application/json'})
    t=time.monotonic()
    try:
        with urllib.request.urlopen(req,timeout=240) as resp:r=json.load(resp)
    except urllib.error.HTTPError as e:
        print(label,e.read()[:550],flush=True)
        raise
    m=r['choices'][0]
    result=dict(prompt=q,answer=m['message'].get('content'),finish=m['finish_reason'],usage=r['usage'],seconds=round(time.monotonic()-t,3))
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(label,result['seconds'],m['finish_reason'],flush=True)
sample('warm','Reply only with the word ready.')
for n in range(3):
    sample('note'+str(n),'Write a concise Obsidian Markdown decision note. Include YAML title and status draft, decision, owners, deadlines, unknowns and a source wikilink. No invented details. Source [[Pilot Sync]]: We chose a two-store pilot, not the proposed ten. Priya will send the checklist by Friday. Morgan suggested a May launch, but we did not set a launch date. No one volunteered for training.')
    sample('code'+str(n),'Write a Python function batches(items, limit, drop_last=False) returning a list of lists in one pass over any iterable. Raise ValueError for nonpositive limit. Discard trailing partial batch only when drop_last. Include four asserts. Output only code.')
if '--audit' in sys.argv:
    for topic,en,zh in json.loads((pathlib.Path(__file__).resolve().parents[1]/'evaluations/questions.json').read_text()):
        for lang,q in [('en',en+' Answer in at most 70 words.'),('zh',zh+' 请用150字以内回答。')]:
            sample(topic+'-'+lang,q,1200)
