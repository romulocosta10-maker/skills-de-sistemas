"""Adaptador didático. Mede a operação completa de um lote sintético local."""

import hashlib
import json
import sys
from time import perf_counter_ns


def consultar(versao, dados, chaves):
    if versao == "varredura-v1":
        return [next(v for k, v in dados if k == chave) for chave in chaves]
    if versao in ("indice-v1", "indice-v2"):
        # A varredura usa a primeira ocorrência e lança StopIteration para chave ausente.
        indice = {}
        for chave, valor in dados:
            indice.setdefault(chave, valor)
        try:
            return [indice[chave] for chave in chaves]
        except KeyError:
            raise StopIteration from None
    raise ValueError("Versão desconhecida")


def main():
    tarefa = json.load(sys.stdin)
    if tarefa["entrada"] not in ("lote-1000", "lote-1000-duplicata") or (
        tarefa["cenario"], tarefa["ambiente"], tarefa["cache"]
    ) != ("consultas-locais", "exemplo-python", "sem-indice-inicial"):
        raise ValueError("Use o plano do exemplo local")
    dados = [(i, i * i) for i in range(1000)]
    if tarefa["entrada"] == "lote-1000-duplicata":
        dados.append((7, -1))  # Repetição com outro valor para verificar a prioridade.
    chaves = [(i * 37 + tarefa["par"]) % 1000 for i in range(1000)]
    inicio = perf_counter_ns()
    saida = consultar(tarefa["versao"], dados, chaves)
    tempo_ms = (perf_counter_ns() - inicio) / 1_000_000
    assinatura = hashlib.sha256(json.dumps(saida).encode()).hexdigest()
    print(json.dumps({"ok": saida == [k * k for k in chaves],
                      "tempo_ms": tempo_ms, "assinatura": assinatura}))


if __name__ == "__main__":
    main()
