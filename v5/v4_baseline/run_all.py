"""Rebuild the offline research experiment. Does not run live LLM calls."""
import subprocess,sys
from pathlib import Path
from benchmark import benchmark
from label_validation import validate_labels
from evaluation import summarize
if __name__=='__main__':
    benchmark();validate_labels();summarize()
    result=subprocess.run([sys.executable,'-m','unittest','-v','test_v4'],capture_output=True,text=True)
    Path('results/regression_tests.txt').write_text(result.stdout+result.stderr)
    print(result.stdout+result.stderr);result.check_returncode()
