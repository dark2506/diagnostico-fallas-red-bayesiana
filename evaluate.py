"""30 escenarios diseniados separadamente: verificacion interna, NO campo.
Matriz: filas = causa esperada, columnas = causa predicha.
"""
import json, csv, time
from pathlib import Path
from knowledge import CAUSES, SYMPTOMS
from model import infer,load_model
OUT=Path(__file__).parent/'outputs'
# Tres escenarios diferentes por cada causa. Variables no listadas = desconocidas.
TESTS={
'C1':[['S15','S1','S9'],['S15','S12'],['S15','S9','S1','S12']],
'C2':[['S4','S5','S1'],['S4','S5','S9'],['S4','S1','S9']],
'C3':[['S8','S12','S10'],['S8','S1','S12'],['S8','S10']],
'C4':[['S2','S3','S11'],['S3','S11'],['S2','S3']],
'C5':[['S2','S5','S6'],['S2','S6'],['S5','S6','S2']],
'C6':[['S14','S6'],['S14','S2','S6'],['S14','S2']],
'C7':[['S10','S9','S4'],['S10','S4','S5'],['S10','S9']],
'C8':[['S13','S17','S4'],['S13','S17','S7'],['S13','S4']],
'C9':[['S7'],['S7','S17'],['S7','S17','S1']],
'C10':[['S16','S1'],['S16','S9','S1'],['S16']],
}
def evaluate():
    m=load_model();labels=list(CAUSES)
    mat=[[0]*len(labels) for _ in labels]
    records=[];top1=top3=0;times=[]
    for exp,cases in TESTS.items():
        for symptoms in cases:
            start=time.perf_counter();ranking=infer(m,symptoms)
            times.append((time.perf_counter()-start)*1000)
            pred=ranking[0][0];mat[labels.index(exp)][labels.index(pred)]+=1
            top1+=exp==pred;top3+=exp in [c for c,p in ranking[:3]]
            records.append({'caso':len(records)+1,'esperada':exp,'sintomas':';'.join(symptoms),
                'predicha':pred,'probabilidad':round(ranking[0][1],4),
                'correcta_top1':int(exp==pred),'correcta_top3':int(exp in [c for c,p in ranking[:3]]),
                'ranking_top3':';'.join(c for c,p in ranking[:3])})
    n=len(records)
    metrics={'n':n,'top1':top1,'top1_pct':round(top1/n*100,2),'top3':top3,'top3_pct':round(top3/n*100,2),
             'latency_ms_mean_local':round(sum(times)/n,4),'latency_ms_max_local':round(max(times),4),
             'labels':labels,'confusion':mat,
             'note':'Escenarios academicos construidos; NO independientes de la base de conocimiento ni diagnosticos verificados por tecnicos.'}
    with (OUT/'casos_evaluados_30.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    with (OUT/'matriz_confusion.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Real / Predicha',*labels]);w.writerows([[label,*row] for label,row in zip(labels,mat)])
    (OUT/'metricas.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
    return metrics
if __name__=='__main__':evaluate()
