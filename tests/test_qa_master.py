"""Regressões do consolidador QA Master. Dados sintéticos, sem dependências externas."""
import importlib.util
import json
import subprocess
import sys
import unittest
from copy import deepcopy
from pathlib import Path

PASTA = Path(__file__).resolve().parents[1] / "skills" / "qa-master"
SCRIPT = PASTA / "scripts" / "resultado.py"
SPEC = importlib.util.spec_from_file_location("qa_resultado", SCRIPT)
qa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(qa)


def exemplo(nome):
    return qa.ler(PASTA / "assets" / (nome + "-exemplo.json"))


class Parecer(unittest.TestCase):
    def setUp(self):
        self.p = exemplo("plano")
        self.d = exemplo("resultados")
        self.p.update(escopo="completo", inventario="Treino fictício — avanço e recuperação")
        self.d["revisao"].update(inventario_conferido=True, evidencias_conferidas=True,
                                 risco_relevante_aberto=False, registro="Casos sintéticos conferidos")
        self.a, self.b = self.d["casos"]
        self.b.clear()
        self.b.update(id="ATV-02", estado="passou", canal="interface", metodo="integrado",
                      observado="Retomou sem pontuar duas vezes", evidencia="Registro de retorno",
                      persistencia=dict(estado="passou", observado="Mantida a etapa 2", evidencia="Tela final"))
        self.vincular()

    def vincular(self):
        self.d["plano_sha256"] = qa.id_plano(self.p)

    def relatorio(self):
        return qa.resumo(self.p, self.d)

    def decisao(self, esperado):
        saida = self.relatorio()
        self.assertTrue(saida.startswith("## " + esperado), saida)
        self.assertNotIn("## APROVADO PARA PRODUÇÃO", saida)

    def test_exemplo_cli(self):
        saida = subprocess.check_output([sys.executable, str(SCRIPT), "assets/plano-exemplo.json",
                                         "assets/resultados-exemplo.json"], cwd=PASTA, text=True)
        self.assertIn("VALIDAÇÃO INSUFICIENTE", saida)
        self.assertIn("Cobertura 1/2", saida)

    def test_completo_requer_confirmacao(self):
        self.decisao("CRITÉRIOS REGISTRADOS ATENDIDOS")
        self.assertIn("casos corrigidos e retestados 1", self.relatorio())

    def test_nao_exige_tela_para_consumidor_sem_tela(self):
        for canal in ("api", "cli", "evento", "biblioteca", "dispositivo"):
            with self.subTest(canal=canal):
                for p, r in zip(self.p["casos"], self.d["casos"]):
                    p.update(canal=canal, persistencia=False)
                    r.update(canal=canal)
                    r.pop("persistencia", None)
                self.vincular()
                self.decisao("CRITÉRIOS REGISTRADOS ATENDIDOS")

    def test_login_isolado(self):
        self.p["casos"].pop()
        self.d["casos"].pop()
        self.p["casos"][0].update(tipo="apoio", jornada="Entrar na conta")
        self.vincular()
        self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_api_nao_substitui_interface(self):
        self.b["canal"] = "api"
        self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_mock_e_unidade(self):
        for metodo in ("simulado", "unitario"):
            self.b["metodo"] = metodo
            self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_omitido_conta_como_pendente(self):
        self.d["casos"].pop()
        self.decisao("VALIDAÇÃO INSUFICIENTE")
        self.assertIn("pendentes 1", self.relatorio())

    def test_plano_alterado(self):
        self.p["casos"].pop()
        with self.assertRaisesRegex(ValueError, "não corresponde"):
            self.relatorio()

    def test_duplicado(self):
        self.b["id"] = self.a["id"].lower()
        with self.assertRaisesRegex(ValueError, "ID repetido"):
            self.relatorio()

    def test_exploratorio_precisa_de_plano(self):
        self.b["id"] = "NOVO"
        with self.assertRaisesRegex(ValueError, "descobertas"):
            self.relatorio()

    def test_ausencia_de_persistencia(self):
        del self.b["persistencia"]
        self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_perda_de_dados(self):
        self.b.update(gravidade="P0", defeito="PERDA")
        self.b["persistencia"].update(estado="falhou", observado="Progresso zerou")
        self.decisao("REPROVADO")

    def test_regressao_falhou_apesar_de_passo_verde(self):
        self.a["gravidade"] = "P0"
        self.a["correcao"]["regressao"].update(estado="falhou", observado="Ainda duplica")
        self.decisao("REPROVADO")
        self.assertIn("casos corrigidos e retestados 0", self.relatorio())

    def test_reteste_omitido_p1(self):
        del self.a["correcao"]["reteste"]
        self.decisao("REPROVADO")

    def test_reteste_texto_livre_recusado(self):
        self.a["correcao"]["reteste"] = "ainda duplica"
        with self.assertRaises(ValueError):
            self.relatorio()

    def test_falha_aberta_sem_reteste(self):
        self.b.update(estado="bloqueado", motivo="Teste interrompido", gravidade="P1", defeito="D2")
        self.decisao("REPROVADO")

    def test_essencial_falhou(self):
        self.b.update(estado="falhou", gravidade="P2", defeito="BUG-01")
        self.decisao("REPROVADO")
        self.assertIn("Defeitos únicos 1 · abertos 1", self.relatorio())

    def test_evidencia_vazia(self):
        for valor in ("", "ok", "OK.", "passou"):
            self.b["evidencia"] = valor
            with self.assertRaises(ValueError):
                self.relatorio()

    def test_resultado_parcial(self):
        self.p["escopo"] = "parcial"
        self.vincular()
        self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_revisao_ausente(self):
        del self.d["revisao"]
        self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_risco_relevante(self):
        self.d["revisao"]["risco_relevante_aberto"] = True
        self.decisao("VALIDAÇÃO INSUFICIENTE")

    def test_ressalva_fora_do_essencial(self):
        extra = deepcopy(self.p["casos"][1])
        extra.update(id="AUX", essencial=False, tipo="apoio")
        self.p["casos"].append(extra)
        self.vincular()
        self.decisao("RESSALVAS")

    def test_sem_amostra(self):
        self.d["casos"].clear()
        self.decisao("VALIDAÇÃO INSUFICIENTE")
        self.assertIn("sem amostra", self.relatorio())

    def test_v1_nao_pode_aprovar(self):
        with self.assertRaisesRegex(ValueError, "formato 2"):
            qa.resumo({"escopo": "completo", "casos": [self.a]}, {})

    def test_chave_json_duplicada(self):
        with self.assertRaisesRegex(ValueError, "duplicada"):
            json.loads('{"estado":"falhou","estado":"passou"}', object_pairs_hook=qa.objeto)


if __name__ == "__main__":
    unittest.main()
