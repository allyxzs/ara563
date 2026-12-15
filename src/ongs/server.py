"""Servidor local do ARA 563 — só 127.0.0.1, só stdlib."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 5630


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara563", "porta": PORTA})
                elif self.path == "/api/demo":
                    self._json(200, core.analisar(core.dados_demo()))
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except Exception as e:  # noqa: BLE001 - devolve o erro em JSON
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            try:
                if self.path != "/api/analisar":
                    self._json(404, {"erro": "rota não encontrada"})
                    return
                tamanho = int(self.headers.get("Content-Length", 0))
                corpo = json.loads(self.rfile.read(tamanho).decode("utf-8"))
                dados = corpo.get("dados", corpo)
                referencia = corpo.get("referencia", core.HOJE_DEMO)
                self._json(200, core.analisar(dados, referencia))
            except Exception as e:  # noqa: BLE001
                self._json(400, {"erro": str(e)})

    return Handler


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 563 em http://127.0.0.1:{porta} (só localhost; Ctrl+C para parar)")
    servidor.serve_forever()
