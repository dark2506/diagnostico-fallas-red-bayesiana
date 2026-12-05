"""Genera dataset sintético auditable y ajusta por frecuencias con Laplace.
NO confundir con datos reales ni resultados de campo.
"""
import csv, json, random
from pathlib import Path
from knowledge import CAUSES, SYMPTOMS, REL, BACKGROUND, SEED
from model import train, save_model, infer
ROOT=Path(__file__).parent
OUT=ROOT/'data'
def generate(n=500,seed=SEED):
    rng=random.Random(seed); labels=list(CAUSES)
    # Muestra simulada segun probabilidades propuestas en Unidad I (NO observadas).
    rows=[]
    for c in labels:
        for _ in range(round(n*CAUSES[c][2])):
            row={'causa':c}
            for s in SYMPTOMS:
                p=REL.get(c,{}).get(s,BACKGROUND[s]);row[s]=int(rng.random()<p)
            rows.append(row)
    rng.shuffle(rows)
    return rows
def main():
    rows=generate()
    with (OUT/'dataset_sintetico_500.csv').open('w',newline='',encoding='utf-8-sig') as f:
        wr=csv.DictWriter(f,fieldnames=['causa',*SYMPTOMS.keys()]);wr.writeheader();wr.writerows(rows)
    m=train(rows,alpha=1.0);save_model(m)
    with (OUT/'matriz_condicional_inicial.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['causa', 'prob_previa_unidad1',*SYMPTOMS.keys()])
        for c in CAUSES:w.writerow([c,CAUSES[c][2]]+[REL.get(c,{}).get(s,BACKGROUND[s]) for s in SYMPTOMS])
    print(json.dumps({'n_train':m['n_train'],'causes':len(CAUSES),'symptoms':len(SYMPTOMS)},ensure_ascii=False))
if __name__=='__main__':main()
