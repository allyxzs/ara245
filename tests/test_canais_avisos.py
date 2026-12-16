import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from canais_avisos import core, server, web  # noqa: E402


class TestNucleo(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertEqual(d["total_avisos"], 6)
        self.assertEqual(d["ativos"], 5)
        self.assertEqual(d["expirados"], 1)

    def test_mural_ordenado_por_urgencia(self):
        mural = core.demo()["mural"]
        self.assertEqual(mural[0]["urgencia"], "critica")
        pesos = [core.PESO[a["urgencia"]] for a in mural]
        self.assertEqual(pesos, sorted(pesos, reverse=True))

    def test_critico_pendente_detectado(self):
        d = core.demo()
        self.assertIn("Prova de matemática mudou para sexta",
                      d["criticos_pendentes"])
        self.assertIn("Troca de turno no feriado", d["criticos_pendentes"])

    def test_taxa_confirmacao(self):
        d = core.demo()
        prova = [a for a in d["avisos"] if a["id"] == "a1"][0]
        self.assertEqual(prova["confirmados"], 21)
        self.assertEqual(prova["pendentes"], 9)
        self.assertEqual(prova["taxa_confirmacao"], 70)

    def test_clareza_penaliza_grito_e_vago(self):
        nota, motivos = core.clareza("AVISO IMPORTANTE LEIAM",
                                     "Coisas da semana passada.")
        self.assertLess(nota, 70)
        self.assertTrue(motivos)
        nota2, _ = core.clareza("Prova mudou para sexta",
                                "Confirme a leitura até quinta, por favor.")
        self.assertEqual(nota2, 100)

    def test_mascaramento(self):
        r = core.analisar({"avisos": [{
            "titulo": "Acesso novo", "canal": "Equipe", "urgencia": "alta",
            "expira_em": "2026-12-20", "publico_total": 2,
            "confirmacoes": ["ana@escola.exemplo"],
            "texto": "Use token=segredo123 e confirme até amanhã."}]})
        texto = json.dumps(r, ensure_ascii=False)
        self.assertNotIn("segredo123", texto)
        self.assertNotIn("ana@escola", texto)
        self.assertIn("token=•••", texto)

    def test_entrada_invalida(self):
        with self.assertRaises(ValueError):
            core.analisar([1, 2])

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("Turma 3B", core.grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = server.make_server(0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}") as resp:
            return resp.read().decode()

    def test_health(self):
        dados = json.loads(self._get("/api/health"))
        self.assertEqual(dados, {"ok": True, "agente": "ara245",
                                 "porta": 2450})

    def test_demo_e_pagina(self):
        self.assertEqual(json.loads(self._get("/api/demo"))["ativos"], 5)
        pagina = self._get("/")
        self.assertIn("Canais de Avisos", pagina)
        self.assertIn("mural", pagina)

    def test_post_analisar(self):
        corpo = json.dumps(core.demo_dados()).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=corpo,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(json.loads(resp.read())["saude"],
                             core.demo()["saude"])


if __name__ == "__main__":
    unittest.main()
