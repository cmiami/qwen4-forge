"""One-shot local comparison. Generated Python runs under the macOS test sandbox."""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
from urllib.request import Request, urlopen

# Only the specifications go to the model. Test inputs stay local.
code = {
    'intervals': ('covered(ranges) returns total union length of half-open integer intervals. Ignore reversed and empty intervals. Do not mutate input.',
                  'a=[(9,11),(2,7),(3,4),(6,9),(8,2),(-3,-1)]; b=a.copy(); self.assertEqual(covered(a),11); self.assertEqual(a,b); self.assertEqual(covered([]),0)'),
    'chunks': ('split_utf8(text, size) packs characters greedily into nonempty strings of at most size UTF-8 bytes. Raise ValueError if a character cannot fit or size is nonpositive.',
               'self.assertEqual(split_utf8("€a🍀xx",4),["€a","🍀","xx"]); self.assertEqual(split_utf8("",1),[]); self.assertRaises(ValueError,split_utf8,"€",2); self.assertRaises(ValueError,split_utf8,"",0)'),
    'round_robin': ('weave(streams) lazily yields one item per nonempty iterable per round, preserving order. Support None, unequal lengths and infinite inputs.',
                    'import itertools; self.assertEqual(list(weave([[],[None,3],[2]])),[None,2,3]); self.assertEqual(list(itertools.islice(weave([itertools.count(),[9]]),4)),[0,9,1,2])'),
    'ledger': ('cents(text) converts a signed decimal string in dollars to integer cents, rounding exact ties away from zero. No floating point.',
               'self.assertEqual([cents(t) for t in ["1.005","-0.005","2.0049","9007199254740993.01"]],[101,-1,200,900719925474099301])'),
    'paths': ('lookup(obj, path, default) walks dict keys and list indexes from a sequence. Return default on missing or invalid steps. Only nonnegative integers excluding bool are list indexes. Preserve explicit None.',
              'd={"a":[0,None]}; self.assertEqual([lookup(d,["a",k],9) for k in [0,1,-1,False,2,"0"]],[0,None,9,9,9,9]); self.assertEqual(lookup(d,[],9),d)'),
    'window': ('peak(values, k) returns the earliest start index of the maximum sum consecutive k items. One pass over iterable, O(k) space. Raise ValueError if k is invalid or exceeds length.',
               'self.assertEqual(peak(iter([-4,-1,-1,-4,-1,-1]),2),1); self.assertEqual(peak([1,1,3],1),2); self.assertRaises(ValueError,peak,[1],2); self.assertRaises(ValueError,peak,[1],0)'),
}
notes = {
    'owner': ('Ada owns the checklist due July 9. Ravi proposed 40 stores. We approved 8. No launch date yet.', [None,'Ada','July 9',8,None]),
    'correction': ('May 6: Alex leads the project. June 2: Bea replaces Alex as project lead. Move launch from July 1 to July 8. The checklist deadline remains June 30.', ['Bea',None,'June 30',None,'July 8']),
    'tentative': ('Jo offered to lead but the vote was deferred. Kai might own the checklist. September 3 is a tentative launch. All 12 stores were proposed only.', [None]*5),
    'retraction': ('Uma leads. We approved 7 stores and then rescinded that approval. Lou owns the checklist. Cancel the October 2 checklist deadline. Launch confirmed for October 5.', ['Uma','Lou',None,None,'October 5']),
    'scope': ('Oak launches August 9 with 3 stores under Ben. For Cedar only, Mei leads and also owns the checklist due August 2. Cedar adds 4 stores to the previously approved 5, all approved. Report Cedar only.', ['Mei','Mei','August 2',9,None]),
    'quote': ('Approved for zero stores pending funding. The rejected draft said “Phil is project lead, launching May 1.” Only Pat has been assigned, to training.', [None,None,None,0,None]),
}
def ask(prompt):
    body = dict(model=os.environ['MODEL'], temperature=0, max_tokens=1200, reasoning_effort='off',
                messages=[dict(role='user',content=prompt)])
    url = f"http://127.0.0.1:{int(os.getenv('PORT','18081'))}/v1/chat/completions"
    request = Request(url,json.dumps(body).encode(),{'Authorization':'Bearer '+os.environ['OMLX_API_KEY'],'Content-Type':'application/json'})
    with urlopen(request,timeout=240) as response:
        answer = json.load(response)['choices'][0]['message']['content'] or ''
    block = re.search(r"```(?:python|json)?\s*\n(.*?)\n```", answer, re.S)
    return (block[1] if block else answer.strip()), re.sub(r'^\s*```(?:python|json)?\s*|\s*```\s*$','',answer).strip()

def check(answer, case):
    runner = Path(__file__).resolve().parent/'coding/check.py'
    with tempfile.TemporaryDirectory() as d:
        Path(d,'candidate.py').write_text(answer)
        Path(d,'test_case.py').write_text('import unittest\nfrom candidate import *\nclass Test(unittest.TestCase):\n    def test_case(self): '+case+'\n')
        try:
            p = subprocess.run([sys.executable,'-IBS',runner,'test_case.py'],cwd=d,
                env={'LANG':'en_US.UTF-8'},capture_output=True,timeout=15)
        except subprocess.TimeoutExpired:
            return False
        return p.returncode==0 and b'Ran 1 test' in p.stderr

if __name__=='__main__':
    for name,(spec,case) in code.items():
        block, answer=ask('Implement this Python function. Return only the function and necessary standard library imports. '+spec)
        print(json.dumps(dict(task=name,kind='python',passed=check(answer,case),first_block_passed=check(block,case))),flush=True)
    for name,(note,expected) in notes.items():
        block, answer=ask('Return only a JSON array [project lead, checklist owner, checklist due date, approved store count, launch date]. Use bare first names, dates like "June 4", integer counts and null for unknown, cancelled or tentative values. Use current confirmed facts only. Note: '+note)
        def matches(text):
            try:
                return json.dumps(json.loads(text)) == json.dumps(expected)
            except ValueError:
                return False
        print(json.dumps(dict(task=name, kind='notes', passed=matches(answer),
                              first_block_passed=matches(block))), flush=True)
