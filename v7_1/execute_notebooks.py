"""Execute trusted research notebooks, leaving the original versions intact."""
from pathlib import Path
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
import tempfile, shutil
ROOT=Path(__file__).resolve().parents[1]
def main():
    for version in ('v6','v7'):
        original=ROOT/version/f'CodeCoach_{version.upper()}.ipynb'
        nb=nbformat.read(original,as_version=4)
        if version=='v7':
            nb.cells[1].source='Executed V7 reproduction. Historical verdicts are proxies, not independent defect labels. Student code is not executed.'
        with tempfile.TemporaryDirectory() as temp:
            target=Path(temp)/version
            shutil.copytree(ROOT/version,target,ignore=shutil.ignore_patterns('__pycache__'))
            km=KernelManager(kernel_name='python3',transport='ipc',ip=str(Path(temp)/'kernel'))
            NotebookClient(nb,km=km,timeout=120,resources={'metadata':{'path':str(target)}}).execute()
        nbformat.validate(nb)
        code=[c for c in nb.cells if c.cell_type=='code']
        assert all(c.execution_count is not None and not any(o.output_type=='error' for o in c.outputs) for c in code)
        dest=ROOT/'v7_1'/f'CodeCoach_{version.upper()}_Executed.ipynb'
        nbformat.write(nb,dest)
        print(f'{dest.name}: {len(code)} code cells executed')
if __name__=='__main__':main()
