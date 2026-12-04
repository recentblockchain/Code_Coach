"""Explicitly opt in to paid network requests; only V4 curated fixture data is used.
Run with --live and provider model IDs; API keys are read from environment, never logged.
"""
import argparse,csv,json,sys,os
from pathlib import Path
ROOT=Path(__file__).parent; sys.path.insert(0,str(ROOT/'v4_baseline'))
from feedback import compare_fixtures

def main():
    p=argparse.ArgumentParser();p.add_argument('--live',action='store_true');p.add_argument('--openai-model');p.add_argument('--anthropic-model');p.add_argument('--mistral-model');p.add_argument('--max-fixtures',type=int,default=4);p.add_argument('--output',default='results/live_or_mock.json');a=p.parse_args()
    models={x:getattr(a,x+'_model') for x in ('openai','anthropic','mistral')}
    if a.live and (not all(models.values()) or not all(os.getenv(x.upper()+'_API_KEY') for x in models)):
        p.error('live mode requires all three model IDs and API keys in environment')
    q=ROOT/'v4_baseline/results';manifest=json.loads((q/'manifest.json').read_text());programs=list(csv.DictReader((q/'programs.csv').open()));cases=list(csv.DictReader((q/'cases.csv').open()))
    for r in programs:
        r['id']=int(r['id']);r['compile_ok']= {'True':True,'False':False}.get(r['compile_ok'],None)
    for r in cases:
        r['id']=int(r['id'])
        for key in ('input','expected','actual'):
            try:r[key]=json.loads(r[key])
            except (ValueError,TypeError):pass
    results=compare_fixtures(manifest,programs,cases,models=models if a.live else None,allow_network=a.live,max_fixtures=a.max_fixtures)
    dest=Path(a.output);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(results,indent=2));print('mode:', 'live' if a.live else 'mock', 'responses:',len(results),'valid:',sum(r['status']=='validated_advisory' for r in results))
if __name__=='__main__':main()
