---
name: otimizar-sistema
description: Diagnostica e otimiza desempenho, estabilidade, precisão e custo de sistemas com profiling e benchmarks reproduzíveis. Use para investigar lentidão, travamentos, FPS, latência, vazão, saturação, escalabilidade, memória, regressões, consumo de recursos ou perda de qualidade em aplicações, serviços, jogos, bancos, automações e agentes.
---

# Otimização de Sistemas

Otimize um fluxo completo que importe para o usuário. Em pedidos gerais de desempenho, busque **reduzir em pelo menos 50% o tempo decorrido** nesse fluxo, preservando o resultado e os limites acordados. Respeite o objetivo explícito do usuário. Se o objetivo for velocidade de desenvolvimento, declare isso no início e meça o ciclo do desenvolvedor. Reserve microbenchmarks e tempo de build para diagnóstico, salvo quando forem o objetivo solicitado.

Ajuste a execução ao pedido. Em uma análise, entregue evidências e hipóteses sem alterar código ou abrir PRs. Em implementação, siga as etapas abaixo até a decisão. Use apenas fixtures, dados sanitizados, dependências locais e serviços simulados. Nunca envie mensagens reais, chame APIs pagas, opere em produção ou execute carga contra serviços externos. Não faça merge nem deploy.

## Preparar

1. **Reconheça o sistema.** Leia as instruções do projeto, manifestos, testes, benchmarks e scripts. Identifique stack, plataformas, processos, dependências e ferramentas disponíveis. Escolha as seções pertinentes em [Métricas e ferramentas por sistema](references/medicao-por-sistema.md). Preserve alterações locais, inclusive arquivos novos. Trabalhe em cópia isolada quando necessário e registre o que nela entrou.
2. **Mapeie o fluxo.** Escolha uma operação frequente, crítica ou degradada com evidência de uso. Declare quem a executa, entradas representativas, início e fim observáveis e o que caracteriza sucesso. Inclua a inicialização quando pertinente. Registre primeiro resultado útil e conclusão separadamente. Em telas, inclua o instante em que a ação principal já responde.
3. **Fixe o plano antes de editar.** Use o [protocolo de medição e entrega](references/protocolo.md). Registre commit de referência e diferenças locais, carga, ambiente, métrica principal, estimador, meta, menor ganho relevante, número de pares, condições de cache, verificações e limites de regressão. Use contratos, testes e objetivos de serviço existentes. Não troque a métrica, o cenário ou o critério de êxito depois de ver os resultados.

## Diagnosticar antes de otimizar

4. **Meça e faça profiling da referência.** Reproduza a operação real em ambiente isolado. Separe uso frio e aquecido, preparação e medição. Guarde os dados brutos, a variabilidade e um comando reproduzível. Registre carga oferecida, sucessos, erros, timeouts e trabalho pendente. Se faltar uma suíte, crie uma medição externa antes de alterar a implementação. Sem base comparável, limite a conclusão ao diagnóstico e à instrumentação possível.
5. **Classifique os gargalos.** Trace o caminho crítico. Separe tempo de espera e trabalho ativo, identifique paralelismo e ranqueie a contribuição exclusiva de cada etapa no total. Investigue algoritmo, consultas, I/O, cache, IPC, contenção, alocações e renderização conforme os sinais. Diferencie causa comprovada de hipótese. Com acesso parcial, use evidência de caixa-preta e declare seu alcance.
6. **Estime o ganho possível.** Aplique a lei de Amdahl às parcelas seriais relevantes e verifique se tempos externos podem ser evitados ou sobrepostos. Registre o teto estimado, as premissas e a medição capaz de refutá-las. Use o teto para orientar o trabalho mesmo quando ficar abaixo da meta.
7. **Comece pelo maior gargalo tratável.** Priorize impacto no fluxo completo, confiança na evidência, risco e esforço. Especifique a hipótese, o teste que a diferencia das alternativas e o caminho de reversão. Evite reescrever a arquitetura sem evidência de benefício.

## Implementar e validar

8. **Faça mudanças pequenas e reversíveis.** Meça cada intervenção relevante, reavalie o gargalo e descarte complexidade sem benefício verificado. Se houver trabalho realmente independente e suporte a agentes, use no máximo três agentes simultâneos no total, contando o responsável pela integração. Selecione especialidades de acordo com os gargalos, como processamento, dados e interface. Dê a cada um escopo, arquivos, contrato e worktree isolado, com a mesma referência. Centralize integração e medições oficiais em uma pessoa ou agente, sem concorrência durante os ensaios. Sem isolamento, execute em série.
9. **Verifique a equivalência.** Execute os testes relevantes antes e depois. Compare a cobertura dos caminhos afetados, contratos, dados antigos, casos extremos, ordem, quantidades, precisão, cancelamento e recuperação. Para saídas variáveis, use casos e critérios fixos por grupo. Confira se a melhoria apenas transferiu trabalho, omitiu resultados, desabilitou validações ou aumentou custo. Reverta somente suas mudanças que falharem nos limites ou não se justificarem.
10. **Teste escala e estabilidade.** Varie volume e concorrência separadamente. Use cenários progressivos, rajadas, estresse limitado e execução prolongada conforme o risco. Fixe limites de segurança e condições de parada. Observe CPU, RAM média, pico e crescimento, GPU, I/O, rede, latências de cauda, vazão, taxa de erros e custo por sucesso conforme aplicável. Confira a experiência percebida e a liberação de recursos. Documente omissões relevantes.
11. **Compare o conjunto final.** Execute pares repetidos A/B e B/A com as mesmas entradas e ambiente, inclusive para as mudanças combinadas contra a referência original. Informe tempos absolutos, mediana, dispersão e p95 ou p99 quando a amostra sustentar. Confira ruído, deriva e efeito da ordem. Para tempos pareados, consulte o [guia do comparador](references/benchmark.md) e use [benchmark.py](scripts/benchmark.py) se compatível. Gere ou amplie no projeto uma suíte reutilizável com fixtures, cenários, um comando de execução e verificações de regressão proporcionais ao risco. Prefira invariantes estáveis em CI e limites de tempo apenas em ambiente comparável.

## Decidir e entregar

12. **Encerre e comunique.** Pare de otimizar ao atingir a meta principal sem regressão ou quando a próxima mudança não puder melhorar materialmente o fluxo. Conclua as validações finais. Não persiga métricas secundárias para completar a meta. Se o ganho não se distinguir do ruído, declare o resultado inconclusivo. Se a meta ficar fora de alcance, informe o ganho verificado e o gargalo restante.

Abra a resposta com o antes e depois do fluxo principal, ganho, amostra, incerteza e decisão. Separe ganhos secundários, regressões e custos de produção não medidos. Inclua testes, limitações, comando para reproduzir o benchmark, como desfazer e onde encontrar as alterações. Em implementação com publicação autorizada, abra de zero a três PRs focados, com título iniciado por `[PERF]`, um por gargalo, somente para as mudanças verificadas mais fortes. Registre dependências e resultado combinado. Sem ganho demonstrável, não abra PR de otimização.
