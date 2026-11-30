"""Gera dados totalmente sintéticos, sem usar registros pessoais."""
import csv, json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data'/'raw'
OFERTAS=['Regular - Ciências Humanas','Regular - Ciências da Natureza','Administração','Desenvolvimento de Sistemas','Inteligência Artificial e Dados']
DISC=['Matemática','Língua Portuguesa','Física','Química','Biologia','História','Geografia']

def gerar():
    RAW.mkdir(parents=True,exist_ok=True)
    rng=random.Random(42); turmas=[]; registros=[[],[],[]]; aluno=0
    for serie in range(1,4):
        for j, oferta in enumerate(OFERTAS if serie==1 else OFERTAS[:-1]):
            turma=f'T{serie}{j+1}'
            turmas.append(dict(id_turma=turma,serie=str(serie),oferta=oferta))
            for _ in range(24):
                aluno+=1; aptidao=rng.gauss(0,0.9)
                for k,disc in enumerate(DISC):
                    base=6.5+0.25*j+aptidao+rng.gauss(0,0.9)-0.15*(k%3)
                    for tri in range(1,4):
                        nota=min(10,max(0,base+0.12*(tri-1)+rng.gauss(0,0.65)))
                        registros[tri-1].append([f'A{aluno:04}',turma,f'D{k+1:02}',2026,tri,f'{nota:.1f}'])
    # Defeitos determinísticos: ausentes, impossíveis, desconhecidos, duplicados e formatos.
    for rows in registros:
        for i in range(0,len(rows),97): rows[i][-1]=''
        rows[1][-1]='12'; rows[2][-1]='-1'; rows[3][-1]='sete'; rows[4][1]='T99'; rows[5][2]='D99'; rows[6][-1]='7,5'; rows[7][1]=' '+rows[7][1].lower()+' '
        rows.append(rows[8].copy())
        # conflito de notas para a mesma chave: ambas devem ser quarentenadas
        conflito=rows[9].copy(); conflito[-1]='0.0' if conflito[-1]!='0.0' else '10.0'; rows.append(conflito)
    for tri,rows in enumerate(registros,1):
        with (RAW/f'notas_{tri}tri.csv').open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f); w.writerow(['id_aluno','id_turma','id_disciplina','ano','trimestre','nota']); w.writerows(rows)
    (RAW/'turmas.json').write_text(json.dumps(turmas,ensure_ascii=False,indent=2),encoding='utf-8')
    with (RAW/'disciplinas.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(['id_disciplina','disciplina','area']); w.writerows((f'D{k+1:02}',d,['Matemática','Linguagens','Natureza','Natureza','Natureza','Humanas','Humanas'][k]) for k,d in enumerate(DISC))
if __name__=='__main__': gerar()
