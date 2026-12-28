# Desempenho e estabilidade

## Estabelecer uma comparação justa

1. Selecione uma jornada observável e a métrica que importa à pessoa. Meça o tempo entre ação e resultado utilizável. Mantenha o mesmo critério antes e depois. Registre revisão, build, hardware, renderizador, navegador, rede, CPU, volume de dados, cache e estado inicial.
2. Use o build de produção local quando viável. Separe inicialização, cache frio e quente. Repita em condições comparáveis e alterne versões quando possível. Informe quantidade de amostras, mediana, dispersão e pior caso. Para duração, calcule a redução por `100 × (antes − depois) / antes` se a base for positiva. Declare ruído e ausência de dados.
3. Use traces e perfis para localizar a etapa dominante. Examine tarefas longas, renderizações, recursos, CPU, memória após retornar ao repouso, consultas, filas, requisições duplicadas e tempo de resposta. Compare o fluxo inteiro após cada intervenção. Verifique se a qualidade, a quantidade de trabalho e o resultado permaneceram iguais.
4. Para web, observe LCP, FCP, TTFB, CLS e responsividade durante a interação. Como alvos iniciais configuráveis, use LCP até 2,5 s, INP até 200 ms e CLS até 0,1. Diferencie uma medida local de uma distribuição em campo. Informe INP apenas com instrumentação adequada ao ciclo de vida da página. Respeite as metas próprias do projeto.
5. Para jogos, registre tempo entre quadros, p95/p99 com amostras suficientes, proporção acima do orçamento, pausas, FPS por trecho e atraso percebido nos controles. Compare cenas equivalentes com muitos eventos. Meça latência de ida e volta, variação e reconexão separadamente. Identifique GPU emulada e rede simulada.

## Executar carga e resistência com limites

Use uma instância isolada destinada a testes. Bloqueie o envio a serviços reais e descarte efeitos externos. Sem uma instância controlada, limite-se a verificações locais proporcionais e registre o impedimento.

- Modele jornadas, proporções de leitura e escrita, usuários independentes, pausas, tamanho dos dados e taxa de chegada. Use a ferramenta mantida pelo projeto ou equivalente, como k6 ou Artillery. Monitore o gerador de carga.
- Defina antes da execução duração, teto de usuários, limites de erro, latência, CPU, memória, conexões e custo compatíveis com o ambiente. Comece com um usuário. Aumente em patamares dentro do teto, por exemplo 10, 50, 100, 500 ou 1.000, apenas com capacidade demonstrada e escopo autorizado. Não trate esses valores como obrigação.
- Interrompa o aumento ao atingir um limite ou detectar erros de integridade. Reduza a carga e confirme recuperação. Registre usuários simultâneos, vazão, taxa de erro, p50/p95/p99 por ação, saturação, filas e maior patamar sustentado pelo tempo informado. Não extrapole capacidade para produção.
- Para resistência, repita tarefas por rodadas de 15 min, 30 min, 1 h ou 4 h conforme risco, autorização e tempo disponível. Faça medições periódicas na mesma fase. Observe sessões renovadas, memória, timers, conexões, listeners, filas e degradação após ociosidade. Separe aquecimento de crescimento contínuo.
- Informe duração real, incidentes e lacunas. Um teste rápido não comprova estabilidade prolongada. Se houver pedido de duração específica, acompanhe até o fim ou documente a interrupção concreta.
