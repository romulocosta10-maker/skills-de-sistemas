"""Conferir um plano QA Master 2 e seus resultados. Não executa nem certifica testes."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ESTADOS = ("passou", "falhou", "pendente", "bloqueado")
GRAVIDADES = ("P0", "P1", "P2", "P3")
CANAIS = ("interface", "api", "cli", "evento", "biblioteca", "dispositivo", "outro")
VAZIOS = {"ok", "passou", "sucesso", "sim", "feito", "teste", "n/a", "-", "...", "sem evidência"}


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def texto(obj, chave):
    exigir(isinstance(obj, dict), f"Esperado objeto para {chave}.")
    valor = obj.get(chave)
    exigir(isinstance(valor, str) and valor.strip(), f"Preencha {chave}.")
    return " ".join(valor.split())


def detalhe(obj, chave):
    valor = texto(obj, chave)
    exigir(valor.casefold().strip(".! ") not in VAZIOS and len(valor) >= 2,
           f"Detalhe {chave} com uma observação ou referência verificável.")
    return valor


def opcao(obj, chave, opcoes):
    valor = texto(obj, chave)
    exigir(valor in opcoes, f"{chave} deve ser um de {', '.join(opcoes)}.")
    return valor


def flag(obj, chave):
    exigir(isinstance(obj.get(chave), bool), f"Use true ou false em {chave}.")
    return obj[chave]


def indice(obj):
    itens = obj.get("casos")
    exigir(isinstance(itens, list), "Informe casos como lista.")
    por_id = {}
    for item in itens:
        chave = texto(item, "id").casefold()
        exigir(chave not in por_id, f"ID repetido em casos — {chave}")
        por_id[chave] = item
    return por_id


def validar_plano(plano):
    exigir(isinstance(plano, dict) and plano.get("formato") == 2,
           "Use plano e resultados separados no formato 2. Consulte references/parecer.md.")
    opcao(plano, "escopo", ("completo", "parcial"))
    detalhe(plano, "objetivo")
    detalhe(plano, "inventario")
    casos = indice(plano)
    exigir(casos, "Plano vazio.")
    for chave, caso in casos.items():
        try:
            for campo in ("jornada", "esperado", "perfil", "condicao"):
                detalhe(caso, campo)
            opcao(caso, "tipo", ("principal", "recuperacao", "apoio"))
            opcao(caso, "canal", CANAIS)
            flag(caso, "persistencia")
            flag(caso, "essencial")
        except ValueError as exc:
            raise ValueError(f"Plano {chave} — {exc}") from exc
    return casos


def id_plano(plano):
    validar_plano(plano)
    dados = json.dumps(plano, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(dados.encode("utf-8")).hexdigest()


def verificacao(dados):
    estado = opcao(dados, "estado", ESTADOS)
    if estado in ("pendente", "bloqueado"):
        return estado, detalhe(dados, "motivo")
    return estado, detalhe(dados, "observado") + " — " + detalhe(dados, "evidencia")


def avaliar(plano, resultado):
    if resultado is None:
        return "pendente", "Ausente dos resultados", "", "", False
    estado, obs = verificacao(resultado)
    motivo = [obs]
    nivel = defeito = ""
    corrigido = "correcao" in resultado
    if estado == "falhou" or corrigido or "gravidade" in resultado or "defeito" in resultado:
        nivel = opcao(resultado, "gravidade", GRAVIDADES)
        defeito = texto(resultado, "defeito")
    if estado in ("pendente", "bloqueado"):
        exigir(not corrigido, "Registre reparo em andamento no histórico. Preserve defeito e gravidade.")
        return estado, obs, nivel, defeito, False
    canal = opcao(resultado, "canal", CANAIS + ("unidade",))
    metodo = opcao(resultado, "metodo", ("integrado", "simulado", "unitario"))
    lacuna = canal != texto(plano, "canal") or metodo != "integrado"
    if lacuna:
        motivo.append(f"Cobertura complementar — {canal}, {metodo}")
    falha = estado == "falhou"
    checagens = []
    if (plano["persistencia"] and estado == "passou") or "persistencia" in resultado:
        checagens.append(("persistencia", resultado.get("persistencia")))
    if corrigido:
        reparo = resultado["correcao"]
        motivo.extend(["Antes — " + detalhe(reparo, "antes"), "Mudança — " + detalhe(reparo, "mudanca")])
        checagens.extend((campo, reparo.get(campo)) for campo in ("reteste", "regressao"))
    for nome, dados in checagens:
        if dados is None:
            lacuna = True
            motivo.append(f"{nome} ausente")
            continue
        situacao, registro = verificacao(dados)
        motivo.append(f"{nome} {situacao} — {registro}")
        falha |= situacao == "falhou"
        lacuna |= situacao in ("pendente", "bloqueado")
    if falha:
        if not nivel:
            # Uma persistência falha pode contradizer o sucesso do passo inicial.
            raise ValueError("Registre falha de persistência com estado falhou, defeito e gravidade.")
        estado = "falhou"
    elif nivel and not corrigido:
        raise ValueError("Não encerre um defeito sem correcao, reteste e regressao.")
    elif lacuna:
        estado = "bloqueado"
    return estado, " · ".join(motivo), nivel, defeito, corrigido and estado == "passou"


def linha(valores):
    return "| " + " | ".join(str(v).replace("|", r"\|") for v in valores) + " |"


def resumo(plano, dados):
    identificador = id_plano(plano)
    exigir(isinstance(dados, dict) and dados.get("plano_sha256") == identificador,
           "O plano não corresponde aos resultados. Confira o plano e a execução.")
    versao, ambiente = texto(dados, "versao"), texto(dados, "ambiente")
    previstos, obtidos = indice(plano), indice(dados)
    extras = sorted(obtidos.keys() - previstos.keys())
    exigir(not extras, "Inclua as descobertas em uma revisão do plano — " + ", ".join(extras))
    revisao = dados.get("revisao")
    parecer = "não registrada"
    revisado = False
    if revisao is not None:
        tipo = opcao(revisao, "tipo", ("propria", "independente"))
        parecer = ("própria" if tipo == "propria" else tipo) + " — " + detalhe(revisao, "registro")
        revisado = all([flag(revisao, "inventario_conferido"), flag(revisao, "evidencias_conferidas"),
                        not flag(revisao, "risco_relevante_aberto")])
    linhas, motivos = [], []
    tipos, defeitos, abertos = set(), set(), set()
    totais = Counter()
    grave = False
    reparos = 0
    for chave, caso in previstos.items():
        cid = texto(caso, "id")
        try:
            estado, obs, nivel, defeito, reparo = avaliar(caso, obtidos.get(chave))
        except ValueError as exc:
            raise ValueError(f"Caso {cid} — {exc}") from exc
        essencial = caso["essencial"]
        if essencial:
            tipos.add(texto(caso, "tipo"))
            if estado != "passou":
                motivos.append(f"{cid} essencial — {estado}")
        if defeito:
            defeitos.add(defeito.casefold())
            if estado != "passou":
                abertos.add(defeito.casefold())
        grave |= (estado != "passou" and nivel in ("P0", "P1")) or (essencial and estado == "falhou")
        reparos += int(reparo)
        totais[estado] += 1
        linhas.append(linha([cid, texto(caso, "jornada"), texto(caso, "canal"),
                             "sim" if essencial else "não", estado, defeito or "—", nivel or "—", obs]))
    if texto(plano, "escopo") != "completo":
        motivos.append("Escopo parcial")
    for tipo in ("principal", "recuperacao"):
        if tipo not in tipos:
            motivos.append(f"Falta caso essencial do tipo {tipo}")
    if not revisado:
        motivos.append("Revisão incompleta ou risco relevante aberto")
    if grave:
        decisao = "REPROVADO PARA PRODUÇÃO"
    elif motivos:
        decisao = "VALIDAÇÃO INSUFICIENTE"
    elif totais["passou"] != len(previstos):
        decisao = "RESSALVAS — REVISAR ANTES DE LIBERAR"
    else:
        decisao = "CRITÉRIOS REGISTRADOS ATENDIDOS — CONFIRMAR PARECER"
    executados = totais["passou"] + totais["falhou"]
    taxa = f"{100 * totais['passou'] / executados:.1f}%" if executados else "sem amostra"
    saida = [
        f"## {decisao}", "", f"{versao} · {ambiente} · escopo {plano['escopo']}",
        texto(plano, "objetivo"), f"Plano {identificador}", f"Revisão {parecer}", "",
        f"Cobertura {executados}/{len(previstos)} ({100 * executados / len(previstos):.1f}%) · "
        f"aprovação entre executados {taxa}",
        f"Passaram {totais['passou']} · falharam {totais['falhou']} · "
        f"bloqueados {totais['bloqueado']} · pendentes {totais['pendente']}",
        f"Defeitos únicos {len(defeitos)} · abertos {len(abertos)} · casos corrigidos e retestados {reparos}",
        "", *["- " + motivo for motivo in motivos], "",
        "| ID | Jornada | Canal exigido | Essencial | Resultado | Defeito | Gravidade | Evidência ou motivo |",
        "|---|---|---|---|---|---|---|---|", *linhas, "",
        "Confira a veracidade dos registros e a cobertura. Este resumo não autoriza publicação."
    ]
    return "\n".join(saida)


def objeto(pares):
    d = {}
    for chave, valor in pares:
        exigir(chave not in d, f"Chave duplicada — {chave}")
        d[chave] = valor
    return d


def ler(caminho):
    fonte = sys.stdin.read() if caminho == "-" else Path(caminho).read_text(encoding="utf-8")
    return json.loads(fonte, object_pairs_hook=objeto)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plano", help="Plano JSON no formato 2")
    parser.add_argument("resultados", nargs="?", help="Resultados JSON ou - para entrada padrão")
    parser.add_argument("--id-plano", action="store_true", help="Validar plano e emitir identificador")
    args = parser.parse_args()
    try:
        plano = ler(args.plano)
        if args.id_plano:
            exigir(not args.resultados, "Não informe resultados ao gerar o identificador.")
            print(id_plano(plano))
        else:
            exigir(args.resultados, "Informe também os resultados ou use --id-plano.")
            print(resumo(plano, ler(args.resultados)))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
