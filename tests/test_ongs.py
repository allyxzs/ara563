import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from ongs import core  # noqa: E402
from ongs.server import fazer_handler  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_deterministica_e_conferida(self):
        self.assertEqual(core.demo(), core.demo())
        r = core.analisar(core.dados_demo())
        self.assertEqual(r["metaTotal"], 45000)
        self.assertEqual(r["arrecadadoTotal"], 38440)
        self.assertEqual(r["progressoGeral"], 85.4)
        self.assertEqual(r["receitaRecorrenteMensal"], 1030)
        self.assertEqual(r["horasTotais"], 46)
        self.assertEqual(r["horasPorVoluntario"][0], {"nome": "Ana", "horas": 12})
        mutirao = [p for p in r["projetos"] if p["nome"] == "mutirão de moradia"][0]
        self.assertEqual(mutirao["situacao"], "meta atingida")
        self.assertIn("R$ 38.440,00", core.demo())

    def test_erros(self):
        dados = core.dados_demo()
        dados["projetos"][0]["meta"] = -1
        with self.assertRaises(ValueError):
            core.analisar(dados)
        dados = core.dados_demo()
        dados["escalas"][0]["data"] = "amanhã"
        with self.assertRaises(ValueError):
            core.analisar(dados)

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("horta comunitária", core.grafico_svg())

    def test_brl(self):
        self.assertEqual(core.brl(38440), "R$ 38.440,00")
        self.assertEqual(core.brl(1030), "R$ 1.030,00")


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_demo_pagina(self):
        _, corpo = self._get("/api/health")
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara563", "porta": 5630})
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["horasTotais"], 46)
        status, pagina = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Caixa de doações", pagina)

    def test_post_analisar_e_erro(self):
        dados = json.dumps({"dados": {
            "projetos": [{"nome": "x", "meta": 100, "arrecadado": 40,
                          "prazo": "2027-01-31"}],
            "doadores": [], "escalas": []}}).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            self.assertEqual(json.loads(r.read())["progressoGeral"], 40.0)
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=b"{quebrado",
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
