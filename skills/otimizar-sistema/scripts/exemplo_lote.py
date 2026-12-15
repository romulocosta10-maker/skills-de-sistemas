"""Adaptador didático. Mede a operação completa de um lote sintético local."""

import hashlib
import json
import sys
from time import perf_counter_ns


def consultar(versao, dados, chaves):
    if versao == "varredura-v1":
        return [next(v for k, v in dados if k == chave) for chave in chaves]
    if versao == "indice-v1":
        indice = dict(dados)
        return [indice[chave] for chave in chaves]
    raise ValueError("Versão desconhecida")


def main():
    tarefa = json.load(sys.stdin)
    if (tarefa["entrada"], tarefa["cenario"], tarefa["ambiente"], tarefa["cache"]) != (
        "lote-1000", "consultas-locais", "exemplo-python", "sem-indice-inicial"
    ):
        raise ValueError("Use o plano do exemplo local")
    dados = [(i, i * i) for i in range(1000)]
    chaves = [(i * 37 + tarefa["par"]) % 1000 for i in range(1000)]
    inicio = perf_counter_ns()
    saida = consultar(tarefa["versao"], dados, chaves)
    tempo_ms = (perf_counter_ns() - inicio) / 1_000_000
    assinatura = hashlib.sha256(json.dumps(saida).encode()).hexdigest()
    print(json.dumps({"ok": saida == [k * k for k in chaves],
                      "tempo_ms": tempo_ms, "assinatura": assinatura}))


if __name__ == "__main__":
    main()
