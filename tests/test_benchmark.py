"""Testes locais do comparador, sem dependências de terceiros."""

import io
import json
import math
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "otimizar-sistema" / "scripts"))
import benchmark as bench


def plano(n=12):
    return dict(cenario="pedidos", ambiente="local", cache="quente", base="antes",
                candidata="depois", entradas=["lote"], pares=n, limite_s=5, meta_pct=50)


def registros(p):
    yield {"formato": 1, "plano": p}
    for t in bench.agenda(p):
        tempo = 100 if t["lado"] == "A" else 40
        yield {"tarefa": t, "resultado": dict(ok=True, tempo_ms=tempo, assinatura="abc")}


def arquivo(linhas):
    return io.StringIO("".join(json.dumps(linha) + "\n" for linha in linhas))


class Comparador(unittest.TestCase):
    def test_ordem_por_entrada(self):
        p = dict(plano(8), entradas=["um", "dois"])
        bench.validar(p)
        tarefas = list(bench.agenda(p))
        for entrada in p["entradas"]:
            lados = "".join(t["lado"] for t in tarefas if t["entrada"] == entrada)
            self.assertIn(lados, ("ABBAABBA", "BAABBAAB"))

    def test_plano_invalido(self):
        for op in (dict(pares=True), dict(pares=1), dict(limite_s=0), dict(meta_pct=math.nan),
                   dict(entradas=[]), dict(entradas=["x", "x"]), dict(candidata="antes"),
                   dict(pares=5, entradas=["a", "b"]), dict(extra=0)):
            with self.subTest(op=op), self.assertRaises(ValueError):
                bench.validar(dict(plano(), **op))

    def test_reproducao(self):
        p = plano()
        r = bench.processar(p, arquivo(registros(p)))
        self.assertEqual((r["A"]["mediana_ms"], r["B"]["mediana_ms"]), (100, 40))
        self.assertEqual(r["reducao_pareada_pct"], 60)
        self.assertEqual(r["ic95_mediana_pct"], [60, 60])
        self.assertEqual(r["por_ordem_pct"], {"AB": 60, "BA": 60})
        self.assertNotIn("p95_ms", r["A"])

    def test_estimador_pareado(self):
        pares = [{"A": 1, "B": 1}, {"B": 10, "A": 100}, {"A": 10, "B": 9}]
        r = bench.resumir(pares, 50)
        self.assertAlmostEqual(r["reducao_pareada_pct"], 10)
        self.assertIsNone(r["ic95_mediana_pct"])

    def test_percentis(self):
        self.assertNotIn("p95_ms", bench.serie(range(1, 100)))
        self.assertEqual(bench.serie(range(1, 101))["p95_ms"], 95)
        self.assertNotIn("p99_ms", bench.serie(range(1, 500)))
        self.assertEqual(bench.serie(range(1, 501))["p99_ms"], 495)

    def test_intervalo_exato(self):
        for n in (5, 6, 9, 12, 37, 100, 500):
            ic = bench.intervalo_mediana(range(n))
            if n < 6:
                self.assertIsNone(ic)
                continue
            k, limite = ic
            self.assertEqual(k + limite, n - 1)
            cauda = sum(math.comb(n, j) for j in range(k + 1))
            self.assertLessEqual(cauda * 40, 2**n)
            self.assertGreater((cauda + math.comb(n, k + 1)) * 40, 2**n)

    def test_regressao_e_incerteza(self):
        for tempos, esperado in [([115] * 6, "regressão temporal"),
                                 ([40, 120] * 3, "ganho inconclusivo"),
                                 ([40, 60] * 3, "ganho com meta incerta"),
                                 ([75] * 6, "ganho abaixo da meta")]:
            pares = [dict(A=100, B=b) if i % 2 else dict(B=b, A=100)
                     for i, b in enumerate(tempos)]
            self.assertEqual(bench.resumir(pares, 50)["sinal_temporal"], esperado)

    def test_saida_divergente_ou_invalida(self):
        for op in (dict(assinatura="xyz"), dict(assinatura=""), dict(ok=False),
                   dict(tempo_ms=-1), dict(tempo_ms=True), dict(tempo_ms=math.inf)):
            p = plano()
            dados = list(registros(p))
            dados[2]["resultado"].update(op)
            with self.subTest(op=op), self.assertRaises(ValueError):
                bench.processar(p, arquivo(dados))

    def test_truncamento_duplicacao_e_ordem(self):
        p = plano()
        dados = list(registros(p))
        for linhas in (dados[:-1], dados + dados[-1:], [dados[0], dados[2], dados[1]] + dados[3:]):
            with self.assertRaises(ValueError):
                bench.processar(p, arquivo(linhas))

    def test_troca_de_plano(self):
        p = plano()
        with self.assertRaises(ValueError):
            bench.processar(dict(p, cache="frio"), arquivo(registros(p)))

    def test_timeout_registrado(self):
        dados = io.StringIO()
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("x", 5)):
            with self.assertRaisesRegex(ValueError, "timeout"):
                bench.processar(plano(), dados, Path("exemplo.py"))
        self.assertEqual(json.loads(dados.getvalue().splitlines()[-1])["resultado"]["erro"], "timeout")


if __name__ == "__main__":
    unittest.main()
