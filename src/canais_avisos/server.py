"""Servidor local do ARA 245 (somente 127.0.0.1)."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core, web


def make_server(porta=core.PORTA):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _json(self, obj, status=200):
            corpo = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)

        def do_GET(self):
            if self.path == "/api/health":
                self._json({"ok": True, "agente": "ara245",
                            "porta": core.PORTA})
            elif self.path == "/api/demo":
                self._json(core.demo())
            elif self.path in ("/", "/index.html"):
                corpo = web.pagina().encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            else:
                self._json({"erro": "rota não encontrada"}, 404)

        def do_POST(self):
            if self.path != "/api/analisar":
                self._json({"erro": "rota não encontrada"}, 404)
                return
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                self._json(core.analisar(dados))
            except (ValueError, TypeError) as exc:
                self._json({"erro": str(exc)}, 400)

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def serve(porta=core.PORTA):
    servidor = make_server(porta)
    print(f"ARA 245 em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
