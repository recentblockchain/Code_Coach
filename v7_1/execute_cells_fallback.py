"""Execute the trusted V6/V7 notebook cells in IPython without kernel sockets."""
import os,shutil,tempfile
from pathlib import Path
import nbformat
from IPython.core.interactiveshell import InteractiveShell
from IPython.utils.capture import capture_output
ROOT=Path(__file__).resolve().parents[1]
def run():
    for version in ('v6','v7'):
        original=ROOT/version/f'CodeCoach_{version.upper()}.ipynb'
        nb=nbformat.read(original,as_version=4)
        if version=='v7':nb.cells[1].source='Reproduced with IPython in-process cell execution because both TCP and IPC Jupyter kernel startup failed in the restricted environment. No student code executed.'
        nb.metadata['execution_method']='IPython in-process; no Jupyter kernel transport'
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/version;shutil.copytree(ROOT/version,target,ignore=shutil.ignore_patterns('__pycache__'));old=os.getcwd();os.chdir(target)
            shell=InteractiveShell.instance()
            try:
                import sys
                sys.path.insert(0,str(target))
                for mod in ('evaluate','compare','analyzer_v6','analyzer_v7','test_v6','test_v7'):sys.modules.pop(mod,None)
                shell.reset(new_session=True)
                count=0
                for cell in nb.cells:
                    if cell.cell_type!='code':continue
                    count+=1
                    # Real execution, captured stdout/stderr, display data and result.
                    with capture_output() as captured:
                        result=shell.run_cell(cell.source,store_history=False)
                    if not result.success:raise RuntimeError(f'{version} cell {count} failed') from (result.error_before_exec or result.error_in_exec)
                    outputs=[]
                    for name,value in [('stdout',captured.stdout),('stderr',captured.stderr)]:
                        if value:outputs.append(nbformat.v4.new_output('stream',name=name,text=value))
                    for o in captured.outputs:outputs.append(nbformat.v4.new_output('display_data',data=o.data,metadata=o.metadata))
                    cell.outputs=outputs;cell.execution_count=count
                nbformat.validate(nb)
                name=ROOT/'v7_1'/f'CodeCoach_{version.upper()}_Executed.ipynb';nbformat.write(nb,name)
                print(f'{name.name}: {count} cells actually executed in IPython')
            finally:
                sys.path.remove(str(target));os.chdir(old)
if __name__=='__main__':run()
