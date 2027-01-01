import argparse,getpass,os
from pathlib import Path
from app import create_app,init,provision
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--db',type=Path,required=True);p.add_argument('--provision',nargs=2,metavar=('USER','ROLE'));a=p.parse_args()
    os.umask(0o077)
    init(a.db)
    if a.provision:provision(a.db,a.provision[0],getpass.getpass('Password (min 12 chars): '),a.provision[1])
    else:
        import uvicorn
        uvicorn.run(create_app(a.db),host='127.0.0.1',port=8088)
