# Investigar a experiência e as regras do produto

## Primeiro uso sem pistas

Prepare um cartão curto para cada perfil plausível. Registre papel, objetivo em linguagem comum, dispositivo ou canal, familiaridade, restrição real e resultado que importa. Escolha perfis pelo produto. Não atribua sentimentos, idade ou nível de leitura sem fundamento. Reproduza as limitações que conseguir e indique as demais.

Exemplo de missão para um responsável em uma plataforma de alfabetização — “Preciso descobrir onde a criança parou ontem e ajudá-la a continuar.” Não nomeie o botão, a página ou a rota. Para o perfil em alfabetização, experimente seguir as pistas visuais e sonoras sem depender dos textos. Não declare que crianças entenderam a tarefa com base nessa simulação.

1. Comece pelo ponto de entrada normal, sem tutorial externo. Use a ajuda que o produto oferece e anote onde foi necessária. Para uma API, CLI ou biblioteca, use a documentação publicada, exemplos de uso e mensagens acessíveis ao consumidor.
2. Registre em cada bifurcação o que estava visível, a escolha, o retorno e o custo do desvio. Meça ações e tempo até o primeiro resultado útil, distinguindo espera do sistema, ação do operador e sobrecarga da automação. Não apresente a velocidade de um robô como tempo humano.
3. Após duas voltas ao mesmo ponto sem pista nova, registre onde a pessoa poderia desistir. Explore outro caminho real ou use ajuda. Diferencie sucesso autônomo, sucesso assistido, bloqueio e desistência simulada. Preserve o atrito inicial mesmo se concluir depois.
4. Em vez de cliques aleatórios, varie uma condição por hipótese. Exemplo — diante de um envio sem feedback, tente uma segunda vez em sandbox e confira a quantidade final. Registre a sequência reproduzível.
5. Em telas, examine início, vazio, preenchimento, carregamento, erro, recuperação, sucesso e retorno quando existirem. Compare capturas com o objetivo do estado. Observe se a ação principal permanece identificável, se a pessoa entende o ocorrido e se consegue prosseguir. Com teclado virtual ou leitor de tela indisponível, declare a lacuna.
6. Retorne após fechar e reabrir. Para uso recorrente, repita depois de ociosidade, nova sessão ou atualização compatível. Registre o intervalo real. Diferencie passagem natural do tempo de relógio simulado. Siga os limites de [resistência](desempenho.md).

## Reconstruir a regra antes de julgar

Crie um mapa por tarefa principal. Cruze os relatos da primeira passagem com requisitos, decisões registradas, documentação, interface, testes e implementação. Identifique a fonte de cada expectativa. O comportamento atual pode estar errado mesmo quando o teste existente passa.

| Pergunta | Registro mínimo |
|---|---|
| Para quem e para quê? | Perfil, necessidade e resultado útil verificável |
| O que permite começar? | Dados, estado, plano e pré-condições documentadas |
| O que muda? | Evento, estado anterior, estado final e efeitos externos simulados |
| O que precisa continuar verdadeiro? | Invariante, unidade, contagem, autoria ou ordem |
| O que ocorre se interromper? | Cancelamento, retomada, nova tentativa e compensação |
| Quem depende do resultado? | Tela seguinte, outro perfil, relatório, fila ou exportação |

Use uma tabela de decisão para combinações que alteram o desfecho. Para um ciclo de vida, percorra transições válidas, cancelamento, repetição e retorno. Teste os dois lados de cada limite relevante. Observe primeiro pelo canal nativo e depois confirme o efeito técnico com dados próprios de teste. Para efeitos assíncronos, fixe prazo conforme contrato e diferencie “aceito”, “em processamento” e “concluído”.

Exemplo fictício com a regra “uma recompensa por atividade concluída e por perfil”.

| Antes | Evento | Resultado esperado |
|---|---|---|
| Em andamento | Fechar e reabrir | Estado recuperável sem recompensa antecipada |
| Em andamento | Concluir | Uma conclusão e uma recompensa |
| Concluída | Repetir confirmação após queda de rede | Continuar com uma recompensa |
| Outro perfil | Concluir a mesma atividade | Progresso independente e uma recompensa própria |

Se a regra de retomada ou recompensa não existir, formule a pergunta e o impacto. Não invente a resposta. Uma hipótese útil tem uma observação capaz de refutá-la. Se a tela mostrar progresso antigo, compare uma nova sessão com a gravação no ambiente de teste para distinguir exibição desatualizada, atraso contratado e perda efetiva de dados.

## Aprofundar pelo risco

- Ao achar uma falha, procure a menor reprodução, um caso semelhante que funciona e um consumidor do resultado. Para cada nova causa, registre um ID de defeito e os IDs de caso afetados. Controle duração e limite de tentativas.
- Para alteração em componente compartilhado, liste quem o utiliza. Reteste pelo menos o fluxo original e um vizinho plausível. Para mudanças em dados, confira registros antigos, novos e compatibilidade com leitura posterior.
- Compare promessa e entrega. Procure funções visíveis sem efeito, becos sem saída, duplicações, passos dispensáveis e objetivos sem rota de conclusão. Registre frequência observada, impacto e alternativa. Diferencie falta de acesso, função ausente e regra ainda indefinida.
- Classifique cada achado antes de agir. **Defeito confirmado** viola critério sustentado por evidência. **Barreira objetiva** impede ou prejudica uma tarefa demonstrável, como botão inacessível ao teclado. Corrija ambos no modo autorizado. **Dúvida de regra**, **nova função**, **redesenho estrutural** e **preferência estética** exigem proposta com alternativas e decisão prévia. Se a incerteza afetar resultado essencial, mantenha o caso bloqueado.
- Se um reparo exigir migração irreversível, mudança de contrato compartilhado ou decisão de negócio, apresente o impacto e a forma de reversão antes de agir. Não use uma reescrita ampla para resolver um sintoma localizado.
