"""Two-hour sequential code generation, checkpoint and regression workload on macOS."""
import json, os, re, sys, time, tempfile, subprocess, hashlib
from pathlib import Path
from urllib.request import Request, urlopen

# Each cycle extends a small in-memory event processor from a clean start.
tasks=[
 ('latest','latest(events) returns a dict of last value per key. Delete keys whose last value is None. Input is a one-pass iterable of pairs.',"self.assertEqual(latest(iter([('a',1),('b',3),('a',None),('c',0)])),{'b':3,'c':0})"),
 ('pages','pages(rows, n) returns lists of at most n items, preserving order, no empty pages. Accept generators. Reject n<=0 with ValueError.',"self.assertEqual(pages(iter(range(5)),2),[[0,1],[2,3],[4]]); self.assertRaises(ValueError,pages,[],0)"),
 ('buckets','buckets(rows) groups key/value pairs into a dict of lists, preserving duplicates and None.',"self.assertEqual(buckets(iter([('a',0),('a',0),('b',None)])),{'a':[0,0],'b':[None]})"),
 ('changes','changes(old,new) returns sorted pairs of changed keys and new values for two dicts with no None values, use None for deletion.',"self.assertEqual(changes({'b':1,'a':2},{'a':2,'c':0}),[('b',None),('c',0)])"),
 ('apply_batch','apply_batch(old, events) returns a new dict applying events over old, using latest on the combined stream. Never mutate input.',"a={'a':2};self.assertEqual(apply_batch(a,iter([('a',None),('z',False)])),{'z':False});self.assertEqual(a,{'a':2})"),
 ('merge','merge(ranges) returns sorted disjoint (start,end) tuples, combining touching and overlapping closed intervals. Reject reversed ranges with ValueError.',"self.assertEqual(merge([(4,8),(2,4),(0,0),(5,7)]),[(0,0),(2,8)]);self.assertRaises(ValueError,merge,[(2,1)])"),
 ('rank','rank(events,n) returns up to n most frequent string keys in pairs, ordered by descending frequency then lexical key. For n<=0 return [].',"self.assertEqual(rank([('z',1),('b',2),('a',1),('z',1)],2),['z','a']);self.assertEqual(rank([],0),[])"),
 ('snapshot','snapshot(events, n) calls latest, sorts resulting pairs by key, then uses pages to return paginated pairs.',"self.assertEqual(snapshot(iter([('b',2),('a',3),('c',4),('b',None)]),1),[[('a',3)],[('c',4)]])"),
 ('inverse','inverse(old,events) returns a sorted list of pairs undoing only the net effect of events on old. Use changes and apply_batch.',"a={'x':3};e=[('b',0),('x',None)]; self.assertEqual(inverse(a,e),[('b',None),('x',3)]);self.assertEqual(apply_batch(apply_batch(a,e),inverse(a,e)),a)"),
 ('layers','layers(deps) returns parallel batches of tasks in alphabetical order. Input maps task names to prerequisites. Include prerequisites absent from keys. Raise ValueError on cycles.',"self.assertEqual(layers({'b':['a'],'c':[],'d':['a','c']}),[['a','c'],['b','d']]);self.assertRaises(ValueError,layers,{'x':['y'],'y':['x']})")
]
dest=Path(sys.argv[1]).resolve()
dest.mkdir(exist_ok=True,parents=True)
limit=int(sys.argv[2]) if len(sys.argv)>2 else 7200
model=os.environ['MODEL']
endpoint=os.environ.get('PORT','18081')
t0=time.monotonic()
i=0
while time.monotonic()-t0 < limit:
    idx=i%len(tasks)
    cycle=dest/('cycle-%04d'%(i//len(tasks)))
    cycle.mkdir(exist_ok=True)
    src=cycle/'events.py'
    prev=src.read_text() if idx else ''
    name,spec,_=tasks[idx]
    test='import unittest\nfrom events import *\nclass Checks(unittest.TestCase):\n'
    for key,_,case in tasks[:idx+1]:
        test+=f'    def test_{key}(self): {case}\n'
    feedback=''
    for retry in range(2):
        prompt=f'Build a pure Python event library. Add only the requested function. You can import standard library helpers. Return a python fenced block with only the new function and necessary imports. No I/O, no executable top-level statements or examples.\nExisting module:\n{prev}\nRequirement: {spec}\n{feedback}'
        payload=dict(model=model,temperature=0.35,max_tokens=1800,reasoning_effort='off',messages=[dict(role='user',content=prompt)])
        req=Request('http://127.0.0.1:'+endpoint+'/v1/chat/completions',json.dumps(payload).encode(),{'Authorization':'Bearer '+os.environ['OMLX_API_KEY'],'Content-Type':'application/json'})
        start=time.monotonic()
        with urlopen(req,timeout=240) as f:r=json.load(f)
        answer=r['choices'][0]['message'].get('content') or ''
        block=re.search(r'```(?:python|py)?\s*\n(.*?)\n```',answer,re.S)
        addition=block[1] if block else ''
        candidate=prev+'\n'+addition+'\n'
        with tempfile.TemporaryDirectory() as d:
            Path(d,'events.py').write_text(candidate)
            Path(d,'test_events.py').write_text(test)
            try:
                p=subprocess.run([sys.executable,'-IBS',str(Path(__file__).with_name('check.py').resolve()),'test_events.py'],cwd=d,env={'LANG':'en_US.UTF-8'},capture_output=True,timeout=16)
                feedback=p.stderr.decode(errors='replace')[-1200:]
                ok=p.returncode==0 and f'Ran {idx+1} test' in feedback
            except subprocess.TimeoutExpired:
                ok=False
                feedback='Test timeout'
        stat=dict(step=i,task=name,retry=retry,ok=ok,seconds=round(time.monotonic()-start,3),elapsed=round(time.monotonic()-t0,2),tokens=r['usage']['completion_tokens'],sha256=hashlib.sha256(candidate.encode()).hexdigest())
        print(json.dumps(stat),flush=True)
        if ok:
            src.write_text(candidate)
            break
        feedback='Previous attempt:\n'+addition+'\nTest feedback:\n'+feedback
    i=i+1 if ok else (i//len(tasks)+1)*len(tasks)
