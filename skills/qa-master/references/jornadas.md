# Executar jornadas com comportamento humano

## Preparar os casos

Comece pelo objetivo de uma pessoa e por um resultado que ela consiga verificar. Descreva cada jornada como pré-condição, ações visíveis, resultado imediato, persistência após recarregar ou reabrir e efeito colateral esperado. Exemplo de critério para criar um projeto com conexão lenta — uma única linha com o nome digitado e a organização correta após recarregar. Verifique também se ainda é possível criar um segundo projeto legítimo.

Nos produtos com tela, use o navegador ou aplicativo e as ferramentas de automação disponíveis no ambiente. Em projetos com Playwright, prefira localizadores por papel e nome, rótulos e asserções que esperam estados observáveis. Use relógios e dados reproduzíveis nos testes de lógica. Reserve hesitações, digitação gradual e cliques rápidos para simular comportamento. Evite esperas fixas como condição de sucesso. Registre a semente quando variar ações. Capture a tela no ponto da falha e ao repetir o caso corrigido.

Crie contextos isolados para pessoas distintas e abas do mesmo contexto para uma única sessão. Use dados de teste exclusivos por execução. Colete erros da página, requisições que falharam e respostas HTTP de erro separadamente. Uma resposta de erro prevista só é aceitável se a interface reagir corretamente. Registre método, rota sem dados sensíveis, status e duração. Não capture cookies, cabeçalhos privados ou corpos com dados de cliente.

## Variar o comportamento

| Perfil | Ações | Resultado a conferir |
|---|---|---|
| Iniciante | Começar sem sessão, usar rótulos e menus visíveis e concluir a primeira tarefa com o mínimo de instruções | Orientação, tempo e cliques até o primeiro resultado útil |
| Experiente | Usar atalhos, busca, filtros, navegação pelo teclado e duas abas | Foco correto, consistência e ações sem perda de contexto |
| Impaciente | Tocar duas vezes, pressionar Enter repetidamente e trocar de tela durante o envio | Uma operação lógica, botões recuperados e nenhum resultado antigo no lugar do novo |
| Distraído | Errar um campo, cancelar, voltar, abandonar um rascunho e retornar | Recuperação previsível e aviso antes de perder alterações |
| Celular | Rolar, tocar perto das bordas, girar, alternar de aplicativo, interromper e retomar | Controles acessíveis, estado preservado e layout utilizável |
| Intensivo | Repetir uma jornada com volume representativo e sessões longas | Resultados estáveis, sem acúmulo de eventos ou degradação progressiva |

## Percorrer o SaaS conforme as funções reais

- **Conta e onboarding**. Teste cadastro, e-mail inválido e repetido, política de senha, confirmação em caixa de teste, login válido e inválido, recuperação pelo fluxo normal, expiração, logout, primeiro acesso, pular e retomar etapas. Use identidades fictícias e quantidade mínima de tentativas.
- **Trabalho principal**. Teste criar, visualizar, editar, cancelar, duplicar, pesquisar, filtrar, ordenar, paginar, importar, exportar, compartilhar dentro do ambiente de teste e excluir só os próprios dados descartáveis. Cubra lista vazia, um registro e virada de página. Compare dados reabertos com a ação original e com a fonte de teste autorizada.
- **Formulários**. Use vazio, espaços, limites de tamanho, acentos, emoji, colagem, zeros, negativos, moeda, datas e fuso, arquivo incompatível ou grande. Confira mensagens associadas ao campo, preservação dos demais valores e nova tentativa válida.
- **Preferências**. Teste tema, idioma, perfil, notificações simuladas, equipe e persistência após nova sessão. Confira a primeira pintura, inclusive ao recarregar em modo escuro.
- **Permissões**. Use duas organizações de teste com dados distintos e papéis previstos. Compare a visibilidade, ações permitidas e recusas com a matriz de permissões documentada. Em testes internos do projeto, confirme regras de autorização no serviço, exportações, cache e troca de conta. Restrinja a análise à revisão defensiva e aos testes autorizados com dados próprios.
- **Assinaturas**. Em sandbox ou simulador, cubra gratuito, trial, expiração, pagamento aprovado ou recusado, renovação, limites, upgrade, downgrade, cancelamento e preservação de dados. Reproduza eventos duplicados ou fora de ordem com fixtures locais. Verifique benefício liberado uma vez, valor, histórico e acesso após nova sessão.
- **Concorrência**. Edite o mesmo item em duas abas. Compare versão final e aviso de conflito com a regra do produto. Simule respostas de busca fora de ordem, interrupção de upload, fechamento de modal e atualização durante salvamento. Confira se a tentativa seguinte não duplica a anterior.
- **Recuperação**. Isole uma falha por vez em simulador local. Exercite offline, timeout, falha transitória, resposta vazia ou incompleta e os códigos 400, 401, 403, 404, 429 e 500 pertinentes. Restabeleça a conexão, aguarde a interface sair do estado de espera e complete a tarefa. Retire a simulação e repita o caminho integrado. Registre separadamente o que usou mocks.
- **Backend**. Acompanhe o mesmo ID fictício desde a ação até a gravação e o trabalho assíncrono. Verifique contratos, duplicidade, paginação, consistência, cancelamento, filas, retentativas e transações no banco de teste. Confirme que o feedback só anuncia conclusões reais.

## Conferir UX, dispositivos e acessibilidade

Inspecione capturas do início, do estado vazio, de carregamento, de erro e de sucesso. Confira rótulos, contraste, hierarquia, alinhamento, feedback de progresso, áreas de toque, elementos cortados, modais e rolagem indevida. Percorra com Tab, Shift+Tab, Enter, Espaço e Escape. Verifique foco visível, retorno de foco, ordem, nomes acessíveis, anúncios de erro e movimento reduzido. Combine análise automatizada disponível com navegação manual. Registre testes efetivos com leitores de tela separadamente.

Para cobertura ampla, distribua a matriz pelos pontos de quebra reais. No mínimo, exercite a jornada central em tela estreita com toque e em desktop com teclado se ambas forem suportadas. Amplie conforme o risco e o escopo.

- Celular em 320×568, 360×800, 375×812, 390×844, 412×915 e 430×932.
- Tablet em 768×1024, 820×1180 e 1024×1366.
- Desktop em 1280×720, 1366×768, 1440×900, 1920×1080 e 2560×1440.
- Teste retrato, paisagem, redimensionamento e zoom de 80%, 100%, 125%, 150% e 200% quando disponíveis. Diferencie zoom real de mudança de viewport ou densidade.
- Use Chromium, Firefox e WebKit disponíveis. Identifique motor, versão, emulação ou aparelho físico. Só declare cobertura de teclado virtual, bateria ou leitor de tela quando realmente observada.

## Adaptar a outros produtos

Em aplicativo desktop, cubra abrir, minimizar, retomar, fechar e reabrir, arquivos, permissões e operações em segundo plano. Identifique explicitamente o que exigiria o aplicativo instalado.

Em jogo, faça uma partida do menu ao resultado, pause, retome e jogue novamente. Teste teclado, toque simultâneo, dificuldade de bots quando oferecida, poderes, colisões e picos de eventos. Em sala privada controlada, use dois clientes independentes e confira entrada, reconexão, placar, fim da partida e revanche. Meça fluidez local separada da latência de rede. Marque qualquer avanço artificial de relógio ou injeção de estado como simulação técnica.

## Usar o canal que entrega valor

- **Site e página de vendas.** Acompanhe a promessa da entrada até a oferta, seleção, destino e confirmação em sandbox. Confira coerência de nome, preço, itens, condições, retorno e chamadas para ação em tela pequena. Um clique não comprova conversão.
- **Aplicativo móvel e PWA.** Teste primeira execução, permissão opcional recusada, mudança de orientação, segundo plano, retomada, offline e sincronização. Compare instalação e atualização quando cabível. Informe o que só foi emulado.
- **Extensão.** Instale em perfil descartável, abra o painel, mude de aba, feche e reabra. Confira estado, mensagens de indisponibilidade e funcionamento após reiniciar o navegador, sem envolver dados reais.
- **Desktop.** Acrescente instalação limpa, atualização sobre dados de teste, salvar, fechar e reabrir projetos. Verifique se cancelar uma tarefa longa permite recomeçar. Diferencie executável empacotado de prévia web.
- **API ou biblioteca.** Parta do contrato de consumo, faça uma chamada ou importe o pacote pelo ponto de entrada público. Verifique conteúdo, tipos, resultado efetivo, erro documentado e nova chamada válida. Testes unitários internos não substituem esse uso.
- **CLI.** Comece pela ajuda pública. Use o executável em diretório temporário. Confira saída padrão, diagnóstico, código de retorno, arquivos e comportamento após erro. Compare com nova execução em processo limpo.
- **Automação e filas.** Dispare o evento de teste pelo mecanismo previsto. Acompanhe o ID até o destino controlado. Em ambiente isolado verifique repetição, ordem, falha parcial, retentativa e recuperação. Distingua fila vazia de efeito entregue.
- **Outros sistemas.** Identifique a fronteira usada de fato pela pessoa ou por outro sistema. Defina uma entrada observável e um efeito verificável. Documente equipamento e dependências ausentes. Um simulador parcial não comprova funcionamento no aparelho físico.

Para produtos híbridos, crie um caso por canal e ambiente relevante. Em um SaaS com API, a pessoa deve concluir pela interface. A verificação de serviço complementa esse caso. Para um produto sem tela, substitua verificações visuais inaplicáveis por clareza da documentação, feedback, diagnóstico e recuperação do canal público.
