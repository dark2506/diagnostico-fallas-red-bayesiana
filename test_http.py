"""Seis verificaciones HTTP locales para la aplicación."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app import Handler

class TestHTTP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, path, data=None, headers=None):
        req = Request(self.base + path, data=data, headers=headers or {})
        try:
            with urlopen(req, timeout=5) as response:
                return response.status, response.read()
        except HTTPError as error:
            return error.code, error.read()

    def test_get_inicio_200(self):
        status, body = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn("Diagnóstico inteligente".encode(), body)

    def test_get_health_200(self):
        status, body = self.request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

    def test_post_formulario_200(self):
        payload = b"symptoms=S2&symptoms=S3&symptoms=S11"
        status, body = self.request(
            "/", payload, {"Content-Type": "application/x-www-form-urlencoded"}
        )
        self.assertEqual(status, 200)
        self.assertIn("Sobrecalentamiento".encode(), body)

    def test_post_api_200_y_tres_recomendaciones(self):
        payload = json.dumps({"sintomas": ["S2", "S3", "S11"]}).encode()
        status, body = self.request(
            "/api/diagnostico", payload, {"Content-Type": "application/json"}
        )
        data = json.loads(body)
        self.assertEqual(status, 200)
        self.assertEqual(len(data["diagnosticos"]), 3)
        self.assertTrue(all(item["recomendaciones"] for item in data["diagnosticos"]))

    def test_post_api_vacia_400(self):
        payload = json.dumps({"sintomas": []}).encode()
        status, body = self.request(
            "/api/diagnostico", payload, {"Content-Type": "application/json"}
        )
        self.assertEqual(status, 400)
        self.assertIn("error", json.loads(body))

    def test_get_ruta_inexistente_404(self):
        status, _ = self.request("/no-existe")
        self.assertEqual(status, 404)

if __name__ == "__main__":
    unittest.main(verbosity=2)
