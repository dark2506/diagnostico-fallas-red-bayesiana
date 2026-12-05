"""Aplicación web de diagnóstico probabilístico con red bayesiana.
Compatible con ejecución local y despliegue en servicios Python como Render.
"""
import html
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from knowledge import CAUSES, SYMPTOMS, RECOMMENDATIONS
from model import load_model, infer

STYLE = """*{box-sizing:border-box}
body{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#f4f7fb;color:#142438}
.wrap{max-width:1130px;margin:auto;padding:24px 16px 54px}
.hero{background:linear-gradient(115deg,#0b2340,#15527b);color:#fff;padding:27px;border-radius:15px}
.hero h1{font-size:28px;margin:10px 0}
.hero p{color:#d7e6f6;line-height:1.6;margin:0}
.tag{background:#295d89;padding:5px 10px;border-radius:50px;font-size:12px}
.layout{display:grid;grid-template-columns:1.15fr .85fr;gap:19px;margin-top:19px}
.card{background:#fff;border:1px solid #dbe4ef;border-radius:14px;padding:19px;box-shadow:0 6px 22px #102a430b}
.card h2{font-size:19px;margin:0 0 10px}
.muted{color:#607187;font-size:13px;line-height:1.55}
.opts{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:17px 0}
.opt{display:flex;gap:7px;border:1px solid #e2e9f2;padding:10px;border-radius:8px;font-size:12.5px;line-height:1.45;cursor:pointer}
.opt input{flex-shrink:0}
.btn{background:#1768b3;border:0;color:#fff;border-radius:9px;padding:13px 18px;font-weight:700;cursor:pointer}
.btn:focus,.opt:focus-within{outline:3px solid #9cc9f1;outline-offset:2px}
.result{margin:12px 0;background:#f4f8fd;border-left:4px solid #2a78bf;border-radius:8px;padding:12px}
.meter{height:8px;background:#d9e6f3;border-radius:8px;overflow:hidden;margin-top:8px}
.meter>span{display:block;height:100%;background:#246bb1}
.tiny{font-size:12px;color:#536983}
.result ul{font-size:12.5px;padding-left:19px;line-height:1.6;margin-bottom:0}
.warn{background:#fff6e8;border:1px solid #f4d7a7;border-radius:9px;padding:12px;font-size:12px;line-height:1.5;color:#765423}
.foot{font-size:12px;color:#667a8f;margin-top:18px}
@media(max-width:780px){.layout,.opts{grid-template-columns:1fr}.hero h1{font-size:23px}}
"""

def _recommendations_html(code):
    items = RECOMMENDATIONS.get(code, [])
    return (
        '<p class="tiny"><b>Recomendaciones iniciales:</b></p><ul>'
        + "".join(f"<li>{html.escape(item)}</li>" for item in items)
        + "</ul>"
    )

def render(selected=None, error=""):
    selected = selected or []
    options = []
    for code, title in SYMPTOMS.items():
        checked = " checked" if code in selected else ""
        options.append(
            f'<label class="opt"><input type="checkbox" name="symptoms" '
            f'value="{code}"{checked}><span><b>{code}</b> · '
            f'{html.escape(title)}</span></label>'
        )

    results = ""
    if selected:
        try:
            ranked = infer(load_model(), selected)
            for pos, (code, probability) in enumerate(ranked[:3], 1):
                title = CAUSES[code][0]
                results += (
                    f'<div class="result"><strong>{pos}. {html.escape(title)}</strong>'
                    f'<div class="meter" role="img" aria-label="Probabilidad relativa '
                    f'{probability * 100:.1f} por ciento"><span style="width:{probability * 100:.1f}%"></span></div>'
                    f'<p class="tiny">Probabilidad relativa: {probability * 100:.1f} %</p>'
                    f'{_recommendations_html(code)}</div>'
                )
        except (ValueError, KeyError, TypeError) as ex:
            error = str(ex)

    if not results:
        results = (
            '<div class="result"><b>Sin diagnóstico todavía</b>'
            '<p class="muted">Selecciona los síntomas observados y presiona '
            'el botón para obtener las tres causas más probables.</p></div>'
        )
    if error:
        results = f'<div class="warn">{html.escape(error)}</div>' + results

    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Prototipo académico de diagnóstico probabilístico de fallas informáticas.">
<title>Diagnóstico Bayesiano | IA II</title><style>{STYLE}</style></head>
<body><div class="wrap">
<header class="hero"><span class="tag">Universidad Nacional de Trujillo · Inteligencia Artificial II</span>
<h1>Diagnóstico inteligente de fallas informáticas</h1>
<p>Aplicación de una red bayesiana para estimar posibles causas a partir de síntomas del equipo, con recomendaciones de verificación. Prototipo académico.</p>
</header>
<main class="layout">
<section class="card"><h2>1. ¿Qué síntomas presenta el equipo?</h2>
<p class="muted">Selecciona los síntomas que observaste. Los no seleccionados se tratan como <b>desconocidos</b>, no como ausentes.</p>
<form method="post" action="/"><div class="opts">{''.join(options)}</div>
<button class="btn" type="submit">Analizar síntomas</button></form></section>
<section class="card"><h2>2. Diagnóstico probabilístico</h2>
<p class="muted">Red bayesiana: una causa principal y 17 nodos de síntomas. Se muestran las tres causas con mayor probabilidad relativa.</p>
{results}
<div class="warn">⚠ Los parámetros proceden de datos sintéticos académicos, no de fallas certificadas en equipos reales. Ante chispas, olor a quemado o batería hinchada, deja de utilizar el equipo y consulta a un técnico.</div>
</section></main>
<footer class="foot">Unidad III · Prototipo académico replicable · Modelo auditable · Los porcentajes se refieren únicamente a las 10 causas modeladas</footer>
</div></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def _send(self, payload, code=200, content_type="text/html; charset=utf-8"):
        encoded = payload.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        if self.path == "/":
            self._send(render())
        elif self.path == "/health":
            try:
                model = load_model()
                healthy = len(model.get("causes", [])) == len(CAUSES)
                payload = json.dumps(
                    {"status": "ok" if healthy else "error", "model_loaded": healthy},
                    ensure_ascii=False,
                )
                self._send(payload, 200 if healthy else 503, "application/json; charset=utf-8")
            except (OSError, ValueError, json.JSONDecodeError):
                self._send(json.dumps({"status": "error", "model_loaded": False}), 503,
                           "application/json; charset=utf-8")
        else:
            self._send("No encontrado", 404, "text/plain; charset=utf-8")

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send("Longitud de contenido inválida", 400, "text/plain; charset=utf-8")
            return
        if length > 65536:
            self._send("Contenido demasiado grande", 413, "text/plain; charset=utf-8")
            return

        raw = self.rfile.read(length)
        if self.path == "/":
            try:
                data = parse_qs(raw.decode("utf-8"), keep_blank_values=True)
                selected = [s for s in data.get("symptoms", []) if s in SYMPTOMS]
                error = "" if selected else "Selecciona al menos un síntoma válido."
                self._send(render(selected, error))
            except UnicodeDecodeError:
                self._send(render(error="No se pudo leer el formulario."), 400)
        elif self.path == "/api/diagnostico":
            try:
                data = json.loads(raw.decode("utf-8"))
                selected = data.get("sintomas", [])
                if not isinstance(selected, list):
                    raise ValueError("sintomas debe ser una lista")
                if any(not isinstance(item, str) for item in selected):
                    raise ValueError("Cada síntoma debe ser un código de texto")
                selected = list(dict.fromkeys(item for item in selected if item in SYMPTOMS))
                if not selected:
                    raise ValueError("Incluye al menos un síntoma válido.")
                ranking = infer(load_model(), selected)
                obj = {
                    "sintomas": selected,
                    "diagnosticos": [
                        {
                            "posicion": position,
                            "codigo": code,
                            "causa": CAUSES[code][0],
                            "probabilidad": round(probability, 6),
                            "recomendaciones": RECOMMENDATIONS[code],
                        }
                        for position, (code, probability) in enumerate(ranking[:3], 1)
                    ],
                    "advertencia": "Prototipo con datos sintéticos; resultados orientativos, no diagnóstico técnico confirmado.",
                }
                self._send(json.dumps(obj, ensure_ascii=False), 200, "application/json; charset=utf-8")
            except (ValueError, TypeError, KeyError, UnicodeDecodeError, json.JSONDecodeError) as ex:
                self._send(json.dumps({"error": str(ex)}, ensure_ascii=False), 400,
                           "application/json; charset=utf-8")
        else:
            self._send("No encontrado", 404, "text/plain; charset=utf-8")

    def log_message(self, fmt, *args):
        # Reduce console noise while keeping the server usable on cloud hosts.
        print("%s - %s" % (self.address_string(), fmt % args))

if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Aplicación escuchando en el puerto {port}")
    server.serve_forever()
