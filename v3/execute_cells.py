import nbformat as nb, contextlib,io,traceback
import matplotlib;matplotlib.use('Agg')
p='TLT_Research_V3.ipynb'; n=nb.read(p,as_version=4); scope={}; count=0
for i,c in enumerate(n.cells):
 if c.cell_type!='code':continue
 print('cell',i,flush=True);count+=1;buf=io.StringIO()
 with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
  try:exec(compile(c.source,f'cell{i}','exec'),scope)
  except Exception:
   traceback.print_exc();print(buf.getvalue(),file=__import__('sys').__stdout__);raise
 c.execution_count=count;c.outputs=[nb.v4.new_output('stream',name='stdout',text=buf.getvalue())];nb.write(n,p)
