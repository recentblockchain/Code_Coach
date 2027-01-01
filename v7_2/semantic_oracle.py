"""Developer-generated semantic check; Python built-in operations are oracle, not student source."""
import json
from pathlib import Path
from analyzer_v72 import analyze,baseline
def run():
    results={name:{'TP':0,'FP':0,'TN':0,'FN':0} for name in ('v7','v7.2')}
    cases=0
    for literal,value in [('[]',[]),('[7]',[7]),('(7,8)',(7,8)),("'abc'",'abc'),("b'ab'",b'ab')]:
        for index in range(-5,6):
            source=f'{literal}[{index}]'
            try:value[index];defect=False
            except IndexError:defect=True
            cases+=1
            for name,fn in [('v7',baseline),('v7.2',analyze)]:
                flag=any(f['kind']=='source_defect' for f in fn(source)['findings'])
                results[name]['TP' if flag and defect else 'FP' if flag else 'FN' if defect else 'TN']+=1
    return {'cases':cases,'developer_generated':True,'untrusted_submissions_executed':0,'results':results}
if __name__=='__main__':
    r=run();Path(__file__).with_name('semantic_oracle_results.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
