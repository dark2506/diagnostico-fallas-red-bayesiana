"""Evalúa las 833 combinaciones de uno, dos y tres síntomas."""
import itertools
import json
from pathlib import Path
from knowledge import SYMPTOMS
from model import infer, load_model

ROOT = Path(__file__).parent
def main():
    model = load_model()
    summary = {"combinaciones_por_tamano": {}, "top1_menor_50_por_tamano": {},
               "total_combinaciones": 0, "top1_menor_50": 0,
               "max_error_normalizacion": 0.0,
               "criterio": "La probabilidad posterior de la primera causa es menor que 0.50."}
    for size in (1, 2, 3):
        cases = list(itertools.combinations(SYMPTOMS.keys(), size))
        count_low = 0
        for case in cases:
            ranking = infer(model, list(case))
            total = sum(prob for _, prob in ranking)
            summary["max_error_normalizacion"] = max(
                summary["max_error_normalizacion"], abs(total - 1.0)
            )
            if ranking[0][1] < 0.50:
                count_low += 1
        summary["combinaciones_por_tamano"][str(size)] = len(cases)
        summary["top1_menor_50_por_tamano"][str(size)] = count_low
        summary["total_combinaciones"] += len(cases)
        summary["top1_menor_50"] += count_low
    summary["normalizacion_correcta_1e_10"] = summary["max_error_normalizacion"] < 1e-10
    output = ROOT / "outputs" / "pruebas_adicionales.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary

if __name__ == "__main__":
    main()
