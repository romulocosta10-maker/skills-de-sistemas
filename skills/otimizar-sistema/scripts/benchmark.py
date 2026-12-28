"""Execute ou resuma pares de medições. Requer apenas Python 3.9+."""

import argparse
import json
import math
import statistics as stats
import subprocess
import sys
from pathlib import Path

CAMPOS = {"cenario", "ambiente", "cache", "base", "candidata", "entradas",
          "pares", "limite_s"}
OPCIONAIS = {"meta_pct", "limites_metricas"}


def texto(valor):
    return isinstance(valor, str) and bool(valor.strip())


def numero(valor):
    return type(valor) in (float, int) and math.isfinite(valor)


def validar(plano):
    if not isinstance(plano, dict) or not CAMPOS <= plano.keys() <= CAMPOS | OPCIONAIS:
        raise ValueError("Campos obrigatórios: " + ", ".join(sorted(CAMPOS)) +
                         ". Opcionais: " + ", ".join(sorted(OPCIONAIS)))
    for campo in ("cenario", "ambiente", "cache", "base", "candidata"):
        if not texto(plano[campo]):
            raise ValueError(f"Campo vazio ou inválido: {campo}")
    if plano["base"] == plano["candidata"]:
        raise ValueError("Identifique versões distintas.")
    entradas = plano["entradas"]
    if (not isinstance(entradas, list) or not entradas or not all(map(texto, entradas))
            or len(set(entradas)) != len(entradas)):
        raise ValueError("Use uma lista de identificadores de entrada únicos.")
    n = plano["pares"]
    if type(n) is not int or n < 2 * len(entradas) or n % len(entradas):
        raise ValueError("Use pelo menos dois pares por entrada e ciclos completos.")
    if not numero(plano["limite_s"]) or plano["limite_s"] <= 0:
        raise ValueError("O limite de tempo em segundos deve ser positivo.")
    if "meta_pct" in plano and (not numero(plano["meta_pct"]) or not 0 < plano["meta_pct"] < 100):
        raise ValueError("A meta percentual deve estar entre 0 e 100, sem os extremos.")
    limites = plano.get("limites_metricas", {})
    if not isinstance(limites, dict) or not all(texto(k) and numero(v) and v >= 0 for k, v in limites.items()):
        raise ValueError("Use limites_metricas com nomes e tetos numéricos não negativos.")


def agenda(plano):
    entradas = plano["entradas"]
    for indice in range(plano["pares"]):
        ciclo, posicao = divmod(indice, len(entradas))
        ordem = "AB" if (ciclo + posicao) % 2 == 0 else "BA"
        for lado in ordem:
            yield {"par": indice + 1, "lado": lado, "entrada": entradas[posicao],
                   "versao": plano["base" if lado == "A" else "candidata"],
                   "cenario": plano["cenario"], "cache": plano["cache"],
                   "ambiente": plano["ambiente"]}


def medir(adaptador, tarefa, limite):
    # O adaptador controla o relógio do fluxo, inclusive em serviços persistentes.
    try:
        saida = subprocess.run(
            [sys.executable, str(adaptador.resolve())],
            input=json.dumps(tarefa).encode(), capture_output=True, timeout=limite,
            check=True,
        )
        return json.loads(saida.stdout.decode("utf-8"))
    except subprocess.TimeoutExpired:
        return {"ok": False, "erro": "timeout"}
    except subprocess.CalledProcessError as exc:
        return {"ok": False, "erro": f"adaptador terminou com código {exc.returncode}"}
    except (UnicodeError, ValueError):
        return {"ok": False, "erro": "saída inválida do adaptador"}


def conferir(registro, esperado):
    if not isinstance(registro, dict) or registro.get("tarefa") != esperado:
        raise ValueError(f"Tarefa fora do plano no par {esperado['par']}.")
    r = registro.get("resultado")
    local = f"Par {esperado['par']}, lado {esperado['lado']}"
    if not isinstance(r, dict) or r.get("ok") is not True:
        erro = r.get("erro", "resultado sem êxito") if isinstance(r, dict) else "saída inválida"
        raise ValueError(f"{local}: {erro}. Série interrompida.")
    if not numero(r.get("tempo_ms")) or r["tempo_ms"] <= 0:
        raise ValueError(f"{local}: tempo_ms inválido.")
    if not texto(r.get("assinatura")):
        raise ValueError(f"{local}: falta a assinatura da saída validada.")
    return r


def serie(tempos):
    valores = sorted(tempos)
    mediana = stats.median(valores)
    saida = {"mediana_ms": mediana,
             "mad_ms": stats.median(abs(x - mediana) for x in valores),
             "min_ms": valores[0], "max_ms": valores[-1]}
    for p, minimo in ((95, 100), (99, 500)):
        if len(valores) >= minimo:
            saida[f"p{p}_ms"] = valores[math.ceil(p * len(valores) / 100) - 1]
    return saida


def intervalo_mediana(valores):
    """IC bilateral conservador por estatísticas de ordem e Bin(n, 1/2)."""
    valores = sorted(valores)
    n = len(valores)
    total = 1 << n
    acumulado, termo, k = 0, 1, 0
    while 40 * (acumulado + termo) <= total:
        acumulado += termo
        termo = termo * (n - k) // (k + 1)
        k += 1
    return [valores[k - 1], valores[n - k]] if k else None


def resumir(pares, meta=None):
    a = [par["A"] for par in pares]
    b = [par["B"] for par in pares]
    ganhos = [100 * (1 - y / x) for x, y in zip(a, b)]
    if not all(map(math.isfinite, ganhos)):
        raise ValueError("Razão de tempos fora do intervalo numérico.")
    por_ordem = {ordem: stats.median(g for g, p in zip(ganhos, pares)
                                     if "".join(p) == ordem) for ordem in ("AB", "BA")}
    ic = intervalo_mediana(ganhos)
    if not ic:
        sinal = "amostra insuficiente para o intervalo"
    elif ic[1] < 0:
        sinal = "regressão temporal"
    elif ic[0] <= 0:
        sinal = "ganho inconclusivo"
    elif meta is None:
        sinal = "ganho temporal observado"
    elif ic[0] >= meta:
        sinal = "intervalo temporal atinge a meta"
    elif ic[1] < meta:
        sinal = "ganho abaixo da meta"
    else:
        sinal = "ganho com meta incerta"
    return {"pares": len(pares), "A": serie(a), "B": serie(b),
            "reducao_pareada_pct": stats.median(ganhos), "por_ordem_pct": por_ordem,
            "ic95_mediana_pct": ic, "meta_pct": meta, "sinal_temporal": sinal,
            "ressalva": "IC pressupõe pares independentes e comparáveis. "
                        "Confira efeito de ordem, saídas e regressões antes de decidir."}


def comparar(plano, grupos, recursos):
    """Preservar estratos e distinguir o sinal de tempo de uma decisão de produto."""
    pares = [par for grupo in grupos.values() for par in grupo]
    meta = plano.get("meta_pct")
    geral = resumir(pares, meta)
    alertas = []

    def conferir_tempos(rotulo, resumo, amostra):
        totais = {lado: math.fsum(p[lado] for p in amostra) for lado in ("A", "B")}
        resumo["total_ms"] = totais
        if totais["B"] > totais["A"]:
            alertas.append(f"{rotulo} — tempo total aumentou")
        if resumo["reducao_pareada_pct"] < 0:
            alertas.append(f"{rotulo} — mediana pareada piorou")
        for percentil in ("p95_ms", "p99_ms"):
            if percentil in resumo["A"] and resumo["B"][percentil] > resumo["A"][percentil]:
                alertas.append(f"{rotulo} — {percentil} aumentou")
        ordens = resumo["por_ordem_pct"].values()
        if min(ordens) < 0 < max(ordens):
            alertas.append(f"{rotulo} — o sentido do ganho muda entre AB e BA")

    conferir_tempos("Conjunto", geral, pares)
    entradas = {}
    for entrada, amostra in grupos.items():
        resumo = resumir(amostra, meta)
        if len(grupos) > 1:
            conferir_tempos(entrada, resumo, amostra)
            if resumo["ic95_mediana_pct"] is None:
                alertas.append(f"{entrada} — amostra insuficiente para o intervalo")
        else:
            resumo["total_ms"] = geral["total_ms"]
        entradas[entrada] = resumo

    tetos = plano.get("limites_metricas", {})
    for entrada, metricas in recursos.items():
        for nome, lados in metricas.items():
            if nome in tetos and lados["B"] > tetos[nome]:
                alertas.append(f"{entrada} — pico de {nome} acima do teto de {tetos[nome]}")
    geral["por_entrada"] = entradas
    geral["picos_metricas"] = recursos
    geral["alertas"] = alertas
    if alertas:
        geral["sinal_agregado"] = geral["sinal_temporal"]
        geral["sinal_temporal"] = "revisão necessária — confira os alertas"
    return geral


def registrar(arquivo, linha):
    arquivo.write(json.dumps(linha, ensure_ascii=False, allow_nan=False) + "\n")
    arquivo.flush()


def ler(arquivo):
    linha = arquivo.readline()
    if not linha:
        raise ValueError("Série incompleta. Preserve o arquivo para diagnóstico.")
    return json.loads(linha)


def processar(plano, arquivo, adaptador=None):
    cabecalho = {"formato": 1, "plano": plano}
    if adaptador:
        registrar(arquivo, cabecalho)
    elif ler(arquivo) != cabecalho:
        raise ValueError("O plano difere do cabeçalho gravado.")
    grupos = {entrada: [] for entrada in plano["entradas"]}
    recursos = {entrada: {} for entrada in grupos}
    par = {}
    for tarefa in agenda(plano):
        if adaptador:
            resultado = medir(adaptador, tarefa, plano["limite_s"])
            registro = {"tarefa": tarefa, "resultado": resultado}
            registrar(arquivo, registro)
        else:
            registro = ler(arquivo)
        r = conferir(registro, tarefa)
        if not par:
            assinatura = r["assinatura"]
        elif r["assinatura"] != assinatura:
            raise ValueError(f"Saídas divergentes no par {tarefa['par']}.")
        entrada, lado = tarefa["entrada"], tarefa["lado"]
        metricas = r.get("metricas", {})
        if not isinstance(metricas, dict):
            raise ValueError("Use um objeto em metricas.")
        for nome in plano.get("limites_metricas", {}):
            valor = metricas.get(nome)
            if not numero(valor) or valor < 0:
                raise ValueError(f"Métrica obrigatória ausente ou inválida: {nome}.")
        for nome, valor in metricas.items():
            if numero(valor):
                picos = recursos[entrada].setdefault(nome, {})
                picos[lado] = max(valor, picos.get(lado, valor))
        par[lado] = r["tempo_ms"]
        if len(par) == 2:
            grupos[entrada].append(par)
            par = {}
    if not adaptador and arquivo.read().strip():
        raise ValueError("Há observações excedentes fora do plano.")
    return comparar(plano, grupos, recursos)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="acao", required=True)
    for nome in ("medir", "resumir"):
        comando = sub.add_parser(nome)
        comando.add_argument("plano", type=Path)
        comando.add_argument("dados", type=Path)
        if nome == "medir":
            comando.add_argument("--adaptador", type=Path, required=True)
    args = cli.parse_args()
    try:
        plano = json.loads(args.plano.read_text(encoding="utf-8"))
        validar(plano)
        adaptador = getattr(args, "adaptador", None)
        if adaptador and not adaptador.is_file():
            raise ValueError("Adaptador local não encontrado.")
        with args.dados.open("x" if adaptador else "r", encoding="utf-8") as arquivo:
            resumo = processar(plano, arquivo, adaptador)
        print(json.dumps(resumo, ensure_ascii=False, allow_nan=False, indent=2))
    except (OSError, ValueError, OverflowError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
