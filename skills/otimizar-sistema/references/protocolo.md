# Protocolo de medição e entrega

## Registrar antes de alterar o projeto

Preencha este registro no relatório de trabalho. Use o conjunto mínimo de cenários que possa mudar a decisão. Preserve a versão registrada do plano e identifique separadamente as explorações.

| Campo | O que fixar |
| --- | --- |
| Resultado | Quem executa a ação, por que importa, ponto de partida, fim observável, unidade de trabalho e condição de êxito |
| Base | Commit, estado local relevante incluindo arquivos novos, hash da cópia de teste, modo de compilação, opções e dependências. Sem Git, use um manifesto com hashes |
| Ambiente | CPU, memória, GPU, dispositivo, sistema, runtime, limites, origem dos dados, cache, rede simulada, concorrência e serviços locais |
| Carga | Fixture, distribuição e volume, ordem, sementes, taxa de chegada, trabalho oferecido, janelas de aquecimento, medição e recuperação |
| Decisão | Métrica, sentido, estimador, meta, menor efeito útil, cenários obrigatórios, amostra, ordem A/B, política de ruído, limites de regressão e de segurança |
| Verificação | Comandos de testes e reprodução, cobertura relevante, saída esperada, tolerâncias, custo, falhas, cancelamento e restauração |

Se for preciso instrumentar, registre a referência intacta primeiro. Prefira um observador externo. Aplique o mesmo instrumento às duas versões, quantifique sua sobrecarga e reconfirme sem o profiler. Separe tempo de compilação, preparação e limpeza do intervalo medido, salvo quando fizerem parte da ação pedida.

## Localizar o limite real

1. Faça uma linha do tempo do evento inicial até a conclusão. Trace esperas, dependências, filas, CPU, I/O e pintura com relógio monotônico e IDs correlacionáveis. Em processos com relógios distintos, use spans ou duração local. Evite somar intervalos concorrentes.
2. Investigue causas conforme o perfil. Procure complexidade crescente, varreduras repetidas, N+1, serialização e cópias, IPC, operações bloqueantes, contenção, paralelismo insuficiente ou excessivo, misses de cache, invalidação, vazamentos e renderizações redundantes. Teste uma hipótese por vez. Registre a previsão e uma observação que a refutaria.
3. Para uma fração serial exclusiva `f` acelerada por um fator `s`, estime a redução por `f × (1 − 1/s)` e a aceleração por `1 / (1 − f + f/s)`. O teto de redução para essa fração é `f`. Se 25 de 40 minutos forem espera inevitável sem sobreposição, restam no máximo 37,5% de redução. Confirme se há como evitar ou sobrepor a espera antes de aceitar esse teto. Refaça o caminho crítico após cada intervenção.
4. Registre para cada candidato o tempo exclusivo, a parcela do total, a incerteza, o ganho possível, os riscos, o esforço e a forma de desfazer. Em vazão, investigue primeiro o recurso saturado e a fila que cresce.

## Comparar sem distorcer o resultado

- Use um piloto para estimar ruído e custo. Exclua o piloto da avaliação final. Defina o número de pares antes da rodada, com base na variação e no efeito mínimo. Em operações demoradas, assuma a incerteza de amostras pequenas. Evite parar no primeiro resultado favorável.
- Execute um par por vez, com a mesma entrada e semente para A e B. Alterne AB e BA por entrada. Isole estado e caches, restaure a mesma base de dados, controle tarefas em segundo plano, energia, temperatura e deriva temporal. Separe primeiro uso, inicialização, cache frio e uso aquecido em séries distintas. Nunca limpe caches globais ou dados do usuário.
- Compare a versão inicial com cada mudança relevante e com o conjunto final integrado. Repita a linha de base na comparação final. Evite somar ganhos isolados. Se houver seleção entre muitas alternativas, confirme o resultado com nova rodada independente já planejada.
- Registre tempos absolutos, mediana e dispersão por versão. Por padrão use a mediana das reduções pareadas `100 × (1 − Bᵢ/Aᵢ)` para tempo. Ela pode diferir da redução entre medianas. Declare o estimador. Preserve uma métrica diferente combinada com o usuário, inclusive p95, taxa de êxito, qualidade ou custo.
- Retenha valores extremos, registre possíveis causas e avalie sensibilidade. Uma falha de instrumentação invalida o par. Documente a ocorrência e repita o par completo conforme o plano. Conte falhas reais, timeouts e itens pendentes. Evite percentis de cauda com poucos dados. Como regra operacional descritiva, o comparador mostra p95 a partir de 100 observações por versão e p99 a partir de 500. Declare o tamanho da amostra e a incerteza.
- Para séries autocorrelacionadas, várias medições por usuário ou cargas heterogêneas, estratifique ou reamostre blocos independentes. Desconfie de diferenças entre AB e BA. Se o intervalo admitir zero, o ganho é inconclusivo. Se houver ganho mas o intervalo cruzar a meta, informe o ganho e a incerteza sobre a meta. Uma métrica secundária favorável não compensa regressão.

## Escalabilidade e estabilidade

| Ensaio | Como executar | O que observar |
| --- | --- | --- |
| Volume | Use dados pequenos, típicos, grandes e extremos representativos. Por exemplo, 100, 1.000, 10.000 e 100.000 itens se couberem no ambiente | Curva de tempo e memória, crescimento superlinear, paginação, GC e perdas |
| Concorrência | Mantenha o tamanho fixo e eleve usuários ou chegadas por degraus, depois simule rajadas | Latência de cauda, vazão concluída, fila, erros e justiça |
| Estresse | Em ambiente descartável, aproxime-se do limite previsto com teto de tempo, CPU, RAM, disco, concorrência e erros. Interrompa ao primeiro limite de segurança | Ponto de saturação, degradação controlada e recuperação após reduzir a carga |
| Resistência | Repita ciclos sob carga típica por duração pré-fixada e inclua períodos ociosos | Tendência de RAM após repouso, descritores, threads, conexões, lentidão progressiva e recuperação |
| Falhas | Simule timeout, desconexão, dados inválidos, dependência lenta e cancelamento | Integridade, consistência, limites de retentativa, retomada, recursos liberados e efeitos duplicados |

Registre o motivo de qualquer ensaio relevante omitido. Se a máquina de teste for o gargalo, limite as conclusões. Não extrapole resultados simulados para custos, capacidade ou disponibilidade reais.

## Entregar uma decisão reproduzível

Abra com o resultado principal em uma frase. Mostre cenário e amostra, A e B com unidades, ganho e incerteza, meta e conclusão. Use uma tabela por regime quando isso evitar mistura de cargas. Em seguida, informe separadamente os demais efeitos.

- Mostre o gargalo inicial, as mudanças mantidas ou descartadas e o limite atual.
- Compare equivalência de saída, cobertura executada, testes, tipos de falha, custos e recursos. Identifique explicitamente o que ficou sem medir em produção.
- Forneça o comando exato que gera a carga e o resultado, os pré-requisitos, versões e fixture ou gerador. Aponte o teste de regressão, alterações, rollback e PRs, se houver. Preserve evidências sem dados pessoais, tokens, segredos ou caminhos privados.
