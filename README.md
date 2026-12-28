# Skills de Sistemas

| Skill | Quando usar | Versão |
| --- | --- | --- |
| [QA Master](skills/qa-master/SKILL.md) | Testar como usuário e analista sênior, corrigir e revalidar. | 2.0.0 |
| [Otimização de Sistemas](skills/otimizar-sistema/SKILL.md) | Medir o gargalo e preservar o comportamento do produto. | 2.0.0 |

## Instalação

Copie a pasta inteira de cada skill desejada para `.agents/skills/` no projeto Codex. Mantenha os arquivos auxiliares nas subpastas originais. Cada skill funciona de forma independente. Consulte o [histórico de versões](CHANGELOG.md) para atualizar apenas a que mudou.

## QA Master

> Use $qa-master em ambiente de teste. Simule o cadastro no celular, interrompa o fluxo e retome. Verifique se o progresso foi salvo e se o cadastro aparece uma única vez. Entregue evidências e liste os passos bloqueados, sem alterar o código.

Comece com uma missão sem pistas do código. Percorra as perspectivas de usuário leigo, comum e avançado, engenheiro de QA e analista sênior. O modo completo é o padrão. Também é possível pedir uma verificação rápida ou aprofundada. Em QA completo com código editável, a skill corrige defeitos objetivos no escopo e separa mudanças de produto que exigem decisão.

Consulte [jornadas](skills/qa-master/references/jornadas.md), [análise de produto](skills/qa-master/references/analise.md), [desempenho](skills/qa-master/references/desempenho.md) e [parecer](skills/qa-master/references/parecer.md).

**Mudança de formato na V2.** O [consolidador](skills/qa-master/scripts/resultado.py) confere dois arquivos, o plano inicial e os resultados vinculados a ele. Consulte o guia de parecer para migrar matrizes antigas. Execute a demonstração com Python 3.9 ou superior, a partir da raiz do repositório.

```bash
QA=skills/qa-master
python3 "$QA/scripts/resultado.py" --id-plano "$QA/assets/plano-exemplo.json"
python3 "$QA/scripts/resultado.py" "$QA/assets/plano-exemplo.json" "$QA/assets/resultados-exemplo.json"
python3 -B -m unittest discover -s tests -p 'test_qa_master.py' -v
```

O exemplo fictício tem uma jornada bloqueada e deve indicar **validação insuficiente**. O resumo confere os dados declarados. Cabe ao revisor confrontá-los com as evidências antes do parecer.

## Otimização de Sistemas

Defina o menor ganho útil para o fluxo solicitado. A skill mede antes de editar e encerra sem alterações quando faltam evidências, o problema já foi resolvido ou a complexidade supera o benefício. Uma meta percentual explícita continua válida.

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

Em implementação, mudanças locais de risco baixo e médio podem avançar quando isoláveis, reversíveis e testáveis. Risco alto exige aprovação específica. A skill limita o trabalho ao objetivo solicitado e a três tentativas sem ganho suficiente por causa. Se a validação falhar, desfaça só a intervenção que não se justificou e confira o estado restaurado.

A QA Master, se disponível, verifica automaticamente os fluxos afetados em modo rápido e somente diagnóstico. Sem ela, faça as verificações diretamente. Use até três agentes no total contando o coordenador, com medições centralizadas e sem concorrência. A publicação autorizada pode incluir até três PRs `[PERF]` por trabalho, agrupados por gargalo, sem merge nem deploy.

### Rodar o exemplo local

O comparador opcional usa Python 3.9 ou superior, sem pacotes externos. A partir da raiz deste repositório, rode em Bash ou shell compatível.

```bash
SKILL_DIR=skills/otimizar-sistema
python3 "$SKILL_DIR/scripts/benchmark.py" medir "$SKILL_DIR/assets/plano-lote.json" lote.jsonl --adaptador "$SKILL_DIR/scripts/exemplo_lote.py"
python3 "$SKILL_DIR/scripts/benchmark.py" resumir "$SKILL_DIR/assets/plano-lote.json" lote.jsonl
```

O campo `meta_pct` é opcional. Para controlar picos de recursos medidos pelo adaptador, declare `limites_metricas`. Confira os alertas por entrada, o tempo somado, os percentis disponíveis e os recursos antes de decidir.

O exemplo executa 12 pares de lotes de 1.000 consultas, incluindo o custo de criar um índice e uma chave duplicada para conferir a precedência. O segundo comando recalcula o resumo a partir das medições salvas. Use outro nome de saída a cada rodada. Os tempos da demonstração não estimam o ganho em outro sistema.

Para medir seu fluxo, siga o [guia do adaptador](skills/otimizar-sistema/references/benchmark.md). O adaptador é código executável. Revise o arquivo, isole as dependências externas e valide o resultado de negócio antes de comparar tempos.

## Verificar as duas skills

```bash
python3 -B -m unittest discover -s tests -v
```

Os testes da QA Master cobrem escopo, canais, revisão, persistência, falhas, regressões e evidências. Os testes de otimização cobrem ordem dos pares, cálculo de redução e incerteza, percentis, timeout, mudanças de plano, séries incompletas, saídas divergentes, regressões por entrada, tetos de recursos e equivalência com duplicatas.
