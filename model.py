"""Red bayesiana C -> S1..S17. Inferencia exacta en logaritmos.
C es una causa principal categorica; S_j son nodos binarios condicionalmente
independientes dada C. No presupone que un sintoma NO marcado este ausente.
"""
import json, math
from pathlib import Path
from knowledge import CAUSES, SYMPTOMS
MODEL_PATH = Path(__file__).parent / 'data' / 'modelo_entrenado.json'
def train(records, alpha=1.0):
    labels=list(CAUSES); symptoms=list(SYMPTOMS)
    counts={c:0 for c in labels}
    positives={c:{s:0 for s in symptoms} for c in labels}
    for row in records:
        c=row['causa']; counts[c]+=1
        for s in symptoms:
            positives[c][s]+=int(row[s])
    n=len(records); k=len(labels)
    return {'n_train':n,'alpha':alpha,'causes':labels,'symptoms':symptoms,
       'priors':{c:(counts[c]+alpha)/(n+alpha*k) for c in labels},
       'likelihoods':{c:{s:(positives[c][s]+alpha)/(counts[c]+2*alpha)
                        for s in symptoms} for c in labels},
       'semantics':'Sintomas seleccionados = presentes; no seleccionados = no observados',
       'origin':'Entrenamiento exclusivamente con registros sinteticos educativos'}
def save_model(model,path=MODEL_PATH):
    Path(path).write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding='utf-8')
def load_model(path=MODEL_PATH):
    return json.loads(Path(path).read_text(encoding='utf-8'))
def infer(model, selected):
    obs=[s for s in dict.fromkeys(selected) if s in SYMPTOMS]
    if not obs: raise ValueError('Selecciona al menos un sintoma.')
    scores={}
    for c in model['causes']:
        scores[c]=math.log(model['priors'][c])+sum(math.log(model['likelihoods'][c][s]) for s in obs)
    maximum=max(scores.values())
    exp={c:math.exp(v-maximum) for c,v in scores.items()}
    z=sum(exp.values())
    result=sorted(((c, exp[c]/z) for c in model['causes']),key=lambda x:x[1],reverse=True)
    return result
