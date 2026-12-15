# Métricas e ferramentas por sistema

Identifique os componentes pelos manifestos, pelo ponto de entrada, pelos processos em execução e pelos limites de rede ou de IPC. Use apenas as linhas pertinentes à operação. Comece pela métrica que descreve o resultado percebido e acrescente sinais que discriminem as causas prováveis.

| Sistema | Métricas que ajudam a decidir | Evidência e cenários úteis |
| --- | --- | --- |
| Web, PWA e extensões | LCP, INP, CLS, tempo até conteúdo útil e primeira ação, bytes, tarefas longas, erros offline | Performance do navegador, profiler do framework e marcas da aplicação. Compare celular modesto e desktop, cache vazio e retorno, service worker, hidratação, imagens, scripts de terceiros simulados e atualização de conteúdo. Diferencie medidas sintéticas de dados de campo. |
| Desktop, Tauri e Electron | Abertura até interação, primeiro item, lote completo, RAM por processo, filas e bytes por mensagem | Correlacione WebView e processo nativo por ID. Separe cópia, serialização, espera por locks, processamento e pintura. Use traces locais, perfis de CPU, alocações e ferramentas como Instruments, perf ou WPR quando disponíveis. Verifique paginação, duplicatas, cancelamento e crescimento com o volume. |
| Mobile nativo ou híbrido | Inicialização fria e quente, latência de toque, quadros atrasados, memória e consumo de energia | Use Android Studio Profiler, Perfetto ou Instruments conforme a plataforma. Registre aparelho, estado térmico, rede simulada e frequência da tela. Teste retomada e conexão intermitente. Identifique emulação. |
| Jogos 2D/3D e WebGL | Tempo de quadro de CPU e GPU, FPS, quadros acima do orçamento, pausas de GC, atraso de entrada e da simulação, latência e jitter | Reproduza comandos com semente, resolução, câmera e física fixas. Meça cenas densas e eventos simultâneos. Compare chamadas de desenho, alocações e tempo por etapa. Use rede local simulada com atraso e perda. Confira estado, estabilidade e qualidade visual. |
| Aplicativo com processo em segundo plano | Tempo até a ação ficar disponível, latência de interação, quadros lentos e memória | Trace do navegador ou profiler do runtime. Separe aquisição dos dados, trabalho na thread principal e renderização. Compare primeira abertura, retorno e entradas longas. Em extensões, observe também a inicialização do processo em segundo plano e a troca de mensagens. |
| API ou serviço | Latência ponta a ponta por rota e faixa de carga, vazão de sucessos, erros e custo por operação concluída | Traces, perfis, métricas do pool e tempos das dependências. Varie concorrência e tamanho da entrada separadamente. Registre a carga oferecida e a concluída para detectar filas e saturação. |
| SaaS e sistemas distribuídos | Latência por cliente e rota, filas, chamadas em cascata, uso de pools, saturação e custo por sucesso | Correlacione traces por requisição. Meça espera em dependências e efeito de retentativas. Modele vários clientes isolados, picos e indisponibilidade parcial com serviços locais. Verifique isolamento de dados e justiça entre clientes. |
| Banco de dados | Latência da consulta e da operação chamadora, linhas processadas, leituras, espera por lock e custo de escrita | Estatísticas de consultas e planos de execução em ambiente compatível. Preserve volume, distribuição e seletividade dos dados. Verifique a repercussão na escrita, no armazenamento e na concorrência. |
| Fila ou pipeline | Tempo da entrada até o resultado, idade dos itens pendentes, vazão concluída, retentativas e duplicatas | Meça por etapa com ID de correlação. Separe espera, execução, retentativas e publicação do resultado. Observe rajadas, lotes grandes e recuperação após falha parcial. Conte saídas úteis únicas ao estimar custo unitário. |
| Automações e agentes | Tempo da tarefa até resultado aceito, quantidade de ações, tokens, chamadas redundantes, custo por acerto, retrabalho e falhas | Reproduza eventos com relógio e dados fixos. Use ferramentas falsas com registro das intenções de escrita, confira idempotência, limite de contexto, retomada e efeitos duplicados. |
| Sistema de IA | Qualidade por tarefa e fatia, tempo até a primeira resposta e até a conclusão quando há streaming, falhas e custo por tarefa resolvida | Use entradas representativas e casos difíceis com critérios de avaliação fixos. Registre modelo, parâmetros, contexto, tokens, chamadas de ferramentas e retentativas conforme aplicável. Compare as versões no mesmo conjunto e verifique se a média esconde perda em casos importantes. |
| Dispositivo embarcado | Cumprimento dos prazos, dispersão dos tempos, uso máximo de memória e energia por ciclo | Use temporizadores, traços do firmware ou medição externa no hardware relevante. Registre placa, firmware, alimentação, frequência e temperatura quando influenciarem o resultado. Exercite ciclos realistas, inclusive retomada e limites térmicos quando pertinentes. |

## Sinais comuns

- Capture CPU média e pico, memória residente média e máxima da árvore de processos, alocações, pausas de GC, disco, rede, concorrência, filas, erros e custo por êxito. Especifique unidade e intervalo de amostragem. Registre GPU, VRAM e energia quando relevantes. Não some memória compartilhada em duplicidade.
- Na interface, marque primeiro resultado válido, atualizações progressivas, resposta aos comandos, frequência e duração dos bloqueios, tempo para cancelar e recuperar, e conclusão com todos os dados. Forneça a distribuição de quadros além do FPS médio. Para 60 Hz, um quadro dispõe de cerca de 16,7 ms.
- Em lotes e streaming, confirme conclusão, ordem, contagem útil, ausência de perdas e duplicatas, trabalho pendente e recursos liberados após o cancelamento. Quando a entrega for progressiva, registre o tempo até o primeiro resultado separadamente da conclusão.

## Escolha pelo acesso

- **Código e ambiente local.** Reproduza a operação pelo ponto de entrada real. Use medidas por componente para explicar um efeito detectado no caminho completo. Simule os serviços externos e documente o comportamento reproduzido e o que ficou fora da medição.
- **Telemetria e ambiente administrado.** Compare janelas equivalentes quanto a tráfego, versão e dependências. Confirme tendências com traces ou logs amostrados e use apenas ambiente de teste isolado para experimentos. Use exportações já disponíveis e anonimizadas para contextualizar o cenário real.
- **Interface externa apenas.** Use uma instância de teste isolada com entradas permitidas ou reproduza registros locais. Sem ambiente seguro, limite-se aos dados existentes. Registre cliente, região, horário, rede e limites de requisição se forem relevantes. Resultados externos podem apontar o cenário em que o problema aparece. O tempo interno de uma dependência só pode ser atribuído quando a interface ou outra evidência o sustentar.

## Carregamento de tela com API

1. Marque a navegação ou interação que inicia o carregamento e o momento em que os dados necessários estão visíveis e a ação principal responde.
2. Na mesma execução, capture a linha do tempo do cliente. Separe espera pela resposta, transferência, processamento dos dados e renderização. Quando houver telemetria interna, correlacione a requisição com o rastro da API e das dependências, como banco, cache ou serviços externos. Para atribuir tempo ao servidor, use os tempos registrados no servidor.
3. Siga as requisições e tarefas que atrasam o resultado. Se a API responder cedo e a tela continuar indisponível, investigue o processamento ou a renderização no cliente. Se uma resposta bloquear a tela e o rastro mostrar uma consulta dominando o tempo do servidor, meça o efeito da melhoria na consulta, na rota e no carregamento completo.
4. Repita com dispositivo, rede, conta e volume de dados comparáveis. Separe a primeira abertura do retorno com cache aquecido quando ambos fizerem parte do uso. Confira se os dados exibidos continuam corretos e atualizados e se a primeira ação depois do carregamento continua responsiva.

## Exemplo de teste que distingue duas causas

Uma fila acumula itens durante os picos. Com a mesma carga de entrada, registre o tempo de espera, o tempo de execução por item e a vazão de resultados válidos. Se aumentar a concorrência em um ambiente de teste elevar a vazão e reduzir a espera com tempo de execução estável, a capacidade dos consumidores era um limite nas condições medidas. Se o tempo de execução subir junto com a espera pelo pool do banco e a vazão pouco mudar, investigue a contenção na dependência antes de aumentar o número de consumidores. Registre duplicatas e retentativas para confirmar que a vazão representa trabalho útil.

## Comparações que evitam falsos ganhos

- Preserve o perfil de chegadas ao medir capacidade. Um cliente que só envia o próximo pedido após a resposta pode reduzir a carga justamente quando o serviço desacelera e esconder a espera sob pico.
- Em erros raros ou qualidade desigual, compare contagens e taxas por cenário. Evite concluir a partir de médias agregadas que misturam tamanhos de entrada ou resultados com critérios diferentes.
- Se a execução de um perfil ou plano adicionar sobrecarga, use-o para localizar a causa e mantenha uma medição separada para quantificar o efeito percebido. Planos executados podem disparar a consulta e seus efeitos. Verifique o ambiente antes de coletá-los.
- Ao calcular custo por unidade, declare o que entrou no custo e use trabalho concluído com qualidade aceitável como denominador. Inclua o desperdício de retentativas ao medir o custo real por resultado.
