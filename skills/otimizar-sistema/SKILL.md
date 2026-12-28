---
name: otimizar-sistema
description: "Diagnostique lentidão, travamentos, FPS, latência, memória, vazão, estabilidade, qualidade e custo. Use para otimizar sistemas, apps, jogos, serviços, bancos, automações ou agentes sem alterar o comportamento esperado. Meça o gargalo real, aplique mudanças pequenas e reversíveis e acione a QA Master nos fluxos afetados. Respeite pedidos de análise sem edição."
---

# Otimização de Sistemas 2.0.0

Preserve o que funciona. Melhore somente o objetivo pedido, com a menor intervenção que entregue benefício comprovado. Aceite encerrar sem mudanças. Respeite a meta explícita do usuário. Sem meta explícita, defina antes de editar o menor benefício útil para aquele uso, em função da experiência, do ruído e do custo de manter a solução. Não imponha um percentual universal.

## 1. Delimitar e preservar

- Para diagnóstico, analise sem editar o projeto nem abrir PR. Para implementação, leia as instruções, registre a revisão e preserve o trabalho existente, inclusive arquivos novos. Use ambiente de teste isolado, dados sintéticos ou sanitizados e serviços locais ou simulados. Não opere em produção, contate clientes, chame APIs pagas ou rode carga externa. Não faça merge nem deploy.
- Escolha o fluxo solicitado. Em pedido amplo, selecione uma tarefa frequente, crítica ou degradada com evidência de uso. Delimite o início, o primeiro resultado útil, a conclusão real e as ações vizinhas que podem ser afetadas. Se o objetivo for o ciclo do desenvolvedor, meça esse ciclo explicitamente. Use microbenchmarks apenas para explicar o efeito, salvo pedido específico.
- Antes de mudar código, registre um plano curto conforme o [protocolo](references/protocolo.md). Fixe a métrica principal, cenários obrigatórios, amostra, menor ganho útil, limites de regressão e forma de desfazer. Registre as invariantes que precisam continuar verdadeiras. Exemplos incluem ordem, duplicatas, precisão, persistência, qualidade visual, cancelamento e tratamento de erros. Preserve evidências da versão inicial e execute os testes pertinentes. Se faltarem testes, crie verificações de comportamento antes da mudança. Sem base comparável ou sem como confirmar equivalência, mantenha o código original e explique a lacuna.

## 2. Encontrar a causa

- Meça a operação pelo ponto de entrada real. Separe uso frio e aquecido, preparação e medição, espera e trabalho ativo. Consulte apenas as [métricas aplicáveis](references/medicao-por-sistema.md). Verifique se o gargalo está na aplicação, no ambiente ou numa dependência. Não atribua tempos internos sem evidência.
- Localize o trecho responsável no caminho crítico. Estime quanto a tarefa completa poderia melhorar, descontando sobreposição e custos novos. Teste uma hipótese por vez. Priorize impacto útil, confiança e simplicidade. Se não houver causa reproduzível ou o teto não justificar o esforço, pare. Registre oportunidades fora do pedido como sugestões.

## 3. Decidir antes de editar

Classifique pelo pior impacto plausível. Reavalie se o alcance crescer. Em pedido de implementação, aja com autonomia nos níveis baixo e médio somente quando a alteração for isolável, testável e reversível.

| Risco | Exemplos e condição para agir |
|---|---|
| Baixo | Cálculo repetido ou renderização desnecessária com efeito local. Compare o caso original, um limite relevante e uma função vizinha. |
| Médio | Cache, consultas, paralelismo ou memória. Trabalhe em cópia isolada, ensaie a reversão e acrescente testes de invalidação, consistência, concorrência, cancelamento ou liberação, conforme a causa. Sem esse controle, limite-se ao diagnóstico. |
| Alto | Migração, mudança de arquitetura, contrato compartilhado, regra de negócio, troca de tecnologia ou risco de perda de dados. Apresente impacto, alternativa menor, validação e reversão. Aguarde aprovação específica para essa intervenção, salvo se já concedida. Continue as tarefas independentes autorizadas. |

Evite novas dependências, abstrações, serviços e refatorações amplas quando uma mudança local resolver. Não altere visual, funcionalidades, validações ou qualidade para aparentar velocidade. Não faça limpeza oportunista.

## 4. Experimentar e revalidar

1. Isole cada intervenção em um conjunto identificável de alterações. Preserve o estado inicial e o último ganho validado. Se houver trabalho independente, use até **três agentes no total**, incluindo o coordenador e a validação. Distribua diagnóstico, implementação e QA. Prefira execução em série para tarefas pequenas. Separe arquivos e ambientes. Centralize medições oficiais sem trabalhos concorrentes.
2. Acione automaticamente **QA Master** quando disponível, em modo rápido, somente diagnóstico e sem subdelegação. Restrinja ao fluxo alterado, à recuperação e aos consumidores diretamente afetados. Passe as regras, a versão e os objetivos sem induzir o resultado. Peça comparação com a referência pelo canal correto. Sem a skill, execute as mesmas verificações diretamente e declare a revisão própria. Uma validação parcial só sustenta o recorte examinado. Não solicite auditoria global nem permita reparos paralelos.
3. Compare resultados e efeitos persistidos. Confira dados antigos, limites, repetições e falhas relevantes. Separe defeitos preexistentes de regressões. Varie volume e concorrência se pertinente. Reserve resistência, estresse e simulação de falha a riscos concretos e ambiente controlado, com limites definidos.
4. Repita pares A/B e B/A em condições equivalentes. Compare cada entrada obrigatória, o conjunto final contra a referência original e o efeito sobre CPU, memória, rede, disco, erros e custo quando relevantes. Para tempos pareados, consulte o [guia do comparador](references/benchmark.md) e use [benchmark.py](scripts/benchmark.py) se compatível. Registre os dados brutos e um comando reproduzível. Confira se a otimização apenas deslocou trabalho para depois, para outro fluxo ou para outro recurso.

## 5. Manter, reverter ou parar

- **Manter** somente quando o ganho for útil, se distinguir do ruído, preservar as invariantes e respeitar os limites em cada cenário obrigatório. Ganho agregado não compensa regressão crítica. Reconfirme a combinação final e conserve testes de regressão proporcionais ao risco.
- **Reverter** a própria intervenção se houver quebra, piora fora dos limites, benefício insuficiente, evidência inconclusiva ou complexidade desproporcional. Descarte o experimento isolado ou desfaça só o próprio trecho. Não use restauração global nem sobrescreva trabalho alheio. Reexecute o caso e confira o estado restaurado. Em conflito, preserve as alterações do usuário, mantenha a candidata isolada e relate o impedimento.
- **Parar** ao resolver o problema, esgotar gargalos relevantes, superar o benefício em risco ou complexidade ou chegar a três tentativas sem ganho suficiente para a mesma causa. Conte intervenções, não repetições de medição. Não consuma tentativas sem hipótese nova. Respeite orçamento menor. Se restar incerteza, explicite-a sem reivindicar ganho.

Abra o parecer com a decisão, antes e depois com unidades, amostra, ganho e incerteza. Identifique causa, risco, cenários preservados, limites não medidos, testes, arquivos, comando de reprodução e como desfazer. Com publicação autorizada, abra até três PRs focados com prefixo `[PERF]`, um por gargalo comprovado. Sem benefício verificado, não abra PR de otimização.
