import json
import os
import socket
import urllib.error
import urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

PORT = 8080
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PROMPT_AGRONOMO = """Eres un agrónomo experto en riego automatizado. Identifica la planta de la imagen y devuelve ÚNICAMENTE un JSON válido con esta estructura:
{
  "nombre_comun": "string",
  "nombre_cientifico": "string",
  "humedad_minima_pct": number (entre 15 para suculentas/cactus y 65 para plantas tropicales),
  "duracion_pulso_ms": number (entre 1000 y 3500 ms para una mini bomba de 5V en maceta de 15cm),
  "consejos": "string breve (máximo 2 oraciones sobre luz y riego)"
}"""


def cargar_api_key():
    env_path = os.path.join(BASE_DIR, ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    if k.strip() == "OPENAI_API_KEY":
                        return v.strip().strip('"').strip("'")
    return os.environ.get("OPENAI_API_KEY", "").strip()


def detectar_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            ip = "127.0.0.1"
    finally:
        s.close()
    return ip


class FloraHandler(SimpleHTTPRequestHandler):
    def _es_ruta_oculta(self):
        partes = [p for p in self.path.split("?")[0].split("/") if p]
        return any(p.startswith(".") for p in partes)

    def _responder_json(self, status_code, obj):
        payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_HEAD(self):
        if self._es_ruta_oculta():
            self.send_error(403, "Forbidden")
            return
        super().do_HEAD()

    def do_GET(self):
        if self._es_ruta_oculta():
            self.send_error(403, "Forbidden")
            return

        clean_path = self.path.split("?")[0]
        if clean_path == "/local-ip":
            self._responder_json(200, {"ip": detectar_ip_local()})
            return

        if clean_path == "/api/config-status":
            self._responder_json(200, {"has_server_key": bool(cargar_api_key())})
            return

        super().do_GET()

    def do_POST(self):
        clean_path = self.path.split("?")[0]
        if clean_path != "/api/analyze":
            self.send_error(404, "Not Found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            body = json.loads(raw_body.decode("utf-8"))
        except Exception:
            self._responder_json(400, {"error": "Solicitud JSON inválida."})
            return

        image_base64 = body.get("image_base64", "")
        custom_key = (body.get("api_key") or "").strip()
        api_key = custom_key or cargar_api_key()

        if not api_key:
            self._responder_json(400, {"error": "MISSING_KEY"})
            return

        if not image_base64:
            self._responder_json(400, {"error": "Falta la imagen para analizar."})
            return

        openai_payload = json.dumps({
            "model": "gpt-4o-mini",
            "response_format": {"type": "json_object"},
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT_AGRONOMO},
                    {"type": "image_url", "image_url": {"url": image_base64, "detail": "low"}},
                ],
            }],
            "max_tokens": 250,
        }).encode("utf-8")

        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=openai_payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
                content = resp_data["choices"][0]["message"]["content"]
                self._responder_json(200, {"result": json.loads(content)})
        except urllib.error.HTTPError as e:
            try:
                err_json = json.loads(e.read().decode("utf-8"))
                msg = err_json.get("error", {}).get("message", f"HTTP {e.code}")
            except Exception:
                msg = f"Error HTTP {e.code} desde OpenAI"
            self._responder_json(e.code, {"error": msg})
        except Exception as e:
            self._responder_json(500, {"error": str(e)})


if __name__ == "__main__":
    os.chdir(BASE_DIR)
    server = ThreadingHTTPServer(("0.0.0.0", PORT), FloraHandler)
    has_key = "SI" if cargar_api_key() else "NO"
    print(f"Servidor FloraAI activo en http://localhost:{PORT}/Main.html | IP Wi-Fi: {detectar_ip_local()} | API Key .env: {has_key}")
    server.serve_forever()
