"""Serve a verified model directory on localhost. Run from the repository root."""
import argparse,json,os,sys,subprocess,tempfile
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('model',type=Path)
ap.add_argument('--profile',choices=['balanced','long','extended','performance','dflash'],default='balanced')
ap.add_argument('--draft',type=Path)
ap.add_argument('--memory-guard', choices=['balanced','aggressive'], default='balanced',
                help='Aggressive reserves less memory for other applications and may increase swap.')
ap.add_argument('--port',type=int,default=18081)
args=ap.parse_args()
model=args.model.resolve()
if not (model/'model.safetensors.index.json').is_file():ap.error('Expected a complete model folder')
if not os.environ.get('OMLX_API_KEY'):ap.error('Set OMLX_API_KEY first')
opts=json.loads(Path('profiles',args.profile+'.json').read_text())
if args.profile=='dflash':
    if not args.draft or not (args.draft/'config.json').is_file():ap.error('Provide --draft with a local DFlash2 folder')
    opts['dflash_draft_model']=str(args.draft.resolve())
os.environ['HF_HUB_OFFLINE']='1'
with tempfile.TemporaryDirectory(prefix='forge-serve-') as folder:
    root=Path(folder)
    (root/'model_settings.json').write_text(json.dumps({'version':4,'models':{model.name:opts}}))
    sys.exit(subprocess.call([Path(sys.executable).parent/'omlx','serve','--headless','--base-path',root,
        '--host','127.0.0.1','--port',str(args.port),'--model-dir',model.parent,'--memory-guard',args.memory_guard,
        '--max-concurrent-requests','1',*([] if args.profile=='long' else ['--no-cache'])]))
