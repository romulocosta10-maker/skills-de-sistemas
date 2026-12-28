"""Consolidar uma matriz JSON em Markdown sem dependências de terceiros."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path


def exigir(condicao, erro):
    if not condicao:
        raise ValueError(erro)


def texto(d, chave):
    valor = d.get(chave)
    exigir(isinstance(valor, str) and valor.strip(), f"Preencha {chave}.")
    return " ".join(valor.split()).replace("|", r"\|")


def resumo(d):
    exigir(isinstance(d, dict), "Informe um objeto JSON.")
    escopo = texto(d, "escopo")
    exigir(escopo in ("completo", "parcial"), "Escopo deve ser completo ou parcial.")
    versao, ambiente = texto(d, "versao"), texto(d, "ambiente")
    casos = d.get("casos")
    exigir(isinstance(casos, list), "Informe casos como uma lista.")
    ids, linhas, reparos = set(), [], []
    totais = Counter()
    essenciais = interface = grave = lacuna = False
    for i, c in enumerate(casos, 1):
        try:
            exigir(isinstance(c, dict), "Caso inválido.")
            cid = texto(c, "id")
            exigir(cid.casefold() not in ids, f"ID repetido {cid}.")
            ids.add(cid.casefold())
            nome = texto(c, "jornada")
            essencial = c.get("essencial")
            exigir(isinstance(essencial, bool), "Use true ou false em essencial.")
            canal = texto(c, "canal")
            estado = texto(c, "estado")
            exigir(estado in ("passou", "falhou", "bloqueado", "pendente"), "Estado inválido.")
            ok = estado == "passou"
            dado = texto(c, "evidencia" if estado in ("passou", "falhou") else "motivo")
            nivel = c.get("gravidade", "")
            if estado == "falhou" or nivel or "correcao" in c:
                exigir(nivel in ("P0", "P1", "P2", "P3"), "Informe gravidade P0 a P3.")
            else:
                exigir(nivel == "", "Gravidade inválida.")
            if "correcao" in c:
                fix = c["correcao"]
                exigir(isinstance(fix, dict) and ok, "Registre correcao só após passar na regressão.")
                dados = [texto(fix, k) for k in ("antes", "mudanca", "reteste", "regressao")]
                reparos.append("| " + " | ".join([cid] + dados) + " |")
            elif ok:
                exigir(not nivel, "Para encerrar uma falha, documente correcao.")
            essenciais |= essencial
            interface |= ok and canal.casefold() == "interface" and essencial
            grave |= (not ok and nivel in ("P0", "P1")) or (essencial and estado == "falhou")
            lacuna |= essencial and not ok
            totais[estado] += 1
            linhas.append("| " + " | ".join([cid, nome, canal, "sim" if essencial else "não",
                                             estado, nivel or "—", dado]) + " |")
        except ValueError as exc:
            raise ValueError(f"Caso {i} — {exc}") from exc

    rodados = totais["passou"] + totais["falhou"]
    taxa = f"{100 * totais['passou'] / rodados:.1f}%" if rodados else "sem amostra"
    if grave:
        decisao = "REPROVADO PARA PRODUÇÃO"
    elif lacuna or not essenciais or not interface or escopo == "parcial":
        decisao = "VALIDAÇÃO INSUFICIENTE"
    elif totais["passou"] < len(casos):
        decisao = "APROVADO COM RESSALVAS"
    else:
        decisao = "APROVADO PARA PRODUÇÃO"
    saida = [
        f"## {decisao}", "", f"{versao} · {ambiente} · escopo {escopo}", "",
        f"Planejados {len(casos)} · executados {rodados} · passaram {totais['passou']} · "
        f"falharam {totais['falhou']} · bloqueados {totais['bloqueado']} · pendentes {totais['pendente']}",
        f"Aprovação entre executados {taxa} · casos corrigidos e retestados {len(reparos)}", "",
        "| ID | Jornada | Canal | Essencial | Resultado | Gravidade | Evidência ou motivo |",
        "|---|---|---|---|---|---|---|", *linhas
    ]
    if reparos:
        saida.extend(["", "| ID | Antes | Alteração | Reteste | Regressão |", "|---|---|---|---|---|", *reparos])
    saida.extend(["", "Parecer limitado à matriz informada. Confira as evidências e a cobertura antes de decidir."])
    return "\n".join(saida)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matriz", help="Caminho JSON ou - para entrada padrão")
    args = parser.parse_args()
    try:
        fonte = sys.stdin.read() if args.matriz == "-" else Path(args.matriz).read_text(encoding="utf-8")
        print(resumo(json.loads(fonte)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
