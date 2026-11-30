import os,subprocess,sys
from .gerar_dados import ROOT
if __name__=='__main__':
    os.chdir(ROOT)
    for args in [[sys.executable,'-m','src.pipeline'],['dbt','build','--profiles-dir','.'],[sys.executable,'-m','src.estatistica'],['dbt','docs','generate','--profiles-dir','.'],[sys.executable,'-m','src.time_travel'],[sys.executable,'-m','src.resposta']]:
        subprocess.run(args,check=True)
