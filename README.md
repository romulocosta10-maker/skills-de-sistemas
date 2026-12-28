# Skills de Sistemas

| Skill | Quando usar | Versão |
| --- | --- | --- |
| [QA Master](skills/qa-master/SKILL.md) | Testar jornadas reais, reproduzir falhas e validar correções. | 1.0.0 |
| [Otimização de Sistemas](skills/otimizar-sistema/SKILL.md) | Encontrar gargalos e medir o ganho de desempenho. | 1.0.0 |

## Instalação

Copie a pasta inteira de cada skill desejada para `.agents/skills/` no projeto Codex. Mantenha os arquivos auxiliares nas subpastas originais. Cada skill funciona de forma independente. Consulte o [histórico de versões](CHANGELOG.md) para atualizar apenas a que mudou.

## QA Master

> Use $qa-master em ambiente de teste. Simule o cadastro no celular, interrompa o fluxo e retome. Verifique se o progresso foi salvo e se o cadastro aparece uma única vez. Entregue evidências e liste os passos bloqueados, sem alterar o código.

Consulte os guias de [jornadas](skills/qa-master/references/jornadas.md), [desempenho](skills/qa-master/references/desempenho.md) e [parecer](skills/qa-master/references/parecer.md). O [script de resultado](skills/qa-master/scripts/resultado.py) consolida uma matriz de testes em Markdown.

## Otimização de Sistemas

Skill em português para descobrir onde um fluxo perde tempo, corrigir o maior gargalo e comprovar o resultado. A meta padrão é **reduzir em pelo menos 50% o tempo de uma operação importante para o usuário**. O relatório separa o ganho medido, a incerteza e o custo em recursos. Quando a meta fica fora de alcance, ele identifica o que ainda limita o fluxo.

[Instruções da skill](skills/otimizar-sistema/SKILL.md) · [Métricas por sistema](skills/otimizar-sistema/references/medicao-por-sistema.md) · [Protocolo](skills/otimizar-sistema/references/protocolo.md) · [Comparador](skills/otimizar-sistema/references/benchmark.md)

**Para implementar uma melhoria**

> Use $otimizar-sistema para otimizar a abertura da lista de pedidos. Meça do clique até a lista completa estar visível e interativa. Verifique se filtros, ordenação e quantidade continuam corretos. Registre também o tempo até aparecer o primeiro pedido e a memória de pico.

**Para investigar sem editar**

> Use $otimizar-sistema para diagnosticar as travadas nas cenas com muitos eventos. Compare o tempo por quadro, as pausas de coleta de lixo e a atividade da GPU. Entregue o diagnóstico sem modificar o projeto.

### Como a decisão é tomada

1. **Preparação** — Identifique a tecnologia, escolha o fluxo e fixe a métrica, a carga e os critérios de regressão.
2. **Diagnóstico** — Meça a referência, trace o caminho crítico, estime o teto de ganho e priorize os gargalos.
3. **Implementação** — Faça mudanças reversíveis, confira equivalência e teste volume, concorrência, estresse e resistência quando forem relevantes.
4. **Validação** — Alterne a ordem de execução das versões, confira a combinação final e informe o antes e depois, os custos, os limites e o comando de reprodução.

Uma lista que carrega mais cedo e perde registros falha na validação. Um ganho no primeiro item é reportado separadamente do tempo para completar a lista.

A skill orienta testes isolados com serviços simulados. A implementação pode envolver até três agentes simultâneos, com trabalho independente e medições centralizadas. Com autorização de publicação, são permitidos até três PRs `[PERF]` por trabalho, agrupados por gargalo, sem merge nem deploy.

### Rodar o exemplo local

O comparador opcional usa Python 3.9 ou superior, sem pacotes externos. A partir da raiz deste repositório, rode em Bash ou shell compatível.

```bash
SKILL_DIR=skills/otimizar-sistema
python3 "$SKILL_DIR/scripts/benchmark.py" medir "$SKILL_DIR/assets/plano-lote.json" lote.jsonl --adaptador "$SKILL_DIR/scripts/exemplo_lote.py"
python3 "$SKILL_DIR/scripts/benchmark.py" resumir "$SKILL_DIR/assets/plano-lote.json" lote.jsonl
```

O exemplo executa 12 pares de lotes de 1.000 consultas, incluindo o custo de criar um índice. O segundo comando recalcula o resumo a partir das medições salvas. Use outro nome de saída a cada rodada. Os tempos da demonstração não estimam o ganho em outro sistema.

Para medir seu fluxo, siga o [guia do adaptador](skills/otimizar-sistema/references/benchmark.md). O adaptador é código executável. Revise o arquivo, isole as dependências externas e valide o resultado de negócio antes de comparar tempos.

### Verificar o comparador

```bash
python3 -B -m unittest discover -s tests -v
```

Os testes cobrem ordem dos pares, cálculo de redução e incerteza, percentis, timeout, mudanças de plano, séries incompletas e saídas divergentes.
