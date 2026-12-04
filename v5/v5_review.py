"""Operational boundary: arbitrary submissions receive source-only review, never compiler or execution.
Compiler-grade analysis is separately exposed for curated fixture IDs only.
"""
import sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'v4_baseline'))
from feedback import student_review
from clang_agent import analyze_trusted
from run_v5 import FIXTURES

def review_submission(source,language,contract=None,**kwargs):
    r=student_review(source,language,contract,**kwargs)
    r['compiler_static']={'status':'not_run_untrusted'}
    return r

def review_fixture(fixture_id):
    found=next((x for x in FIXTURES if x[0]==fixture_id),None)
    if found is None:raise ValueError('unknown curated fixture')
    _,_,source=found
    report=review_submission(source,'C++')
    report['compiler_static']=analyze_trusted(source)
    return report
