# Plano, execução e parecer da QA Master 2.0.0

## Separar o que deveria acontecer do que aconteceu

1. Antes da exploração, registre as missões e expectativas iniciais. Guarde o histórico, inclusive desvios, ajudas, falhas anteriores e versões. Faça o inventário de funções com base nos objetivos e nas superfícies reais do produto. Identifique o que justificaria impedir a liberação.
2. Antes da execução formal, crie um plano a partir de [plano-exemplo.json](../assets/plano-exemplo.json). Faça um caso por jornada, canal e condição relevante. Atribua IDs estáveis. Preserve o plano original e seu identificador fora do alcance das edições de implementação. Para uma nova descoberta, amplie o plano com outro ID, registre a diferença, reconfira os casos validados e vincule os resultados à nova revisão. Não retire falhas nem rebaixe critérios para aprovar.
3. Preencha [resultados-exemplo.json](../assets/resultados-exemplo.json) em uma cópia nova, substituindo todo o conteúdo fictício. Use os resultados finais da mesma versão e ambiente por matriz. Mantenha a trilha de alterações e retestes à parte. Para múltiplas matrizes, consolide todos os ambientes exigidos. Uma lacuna essencial em qualquer um deles impede o parecer favorável do produto.
4. Execute os comandos abaixo a partir da pasta da skill, ajustando os caminhos dos JSONs. O primeiro emite o identificador a copiar em `plano_sha256` antes da execução. O segundo gera um resumo em Markdown. Os exemplos incluídos devem resultar em **validação insuficiente**.

```bash
python3 scripts/resultado.py --id-plano assets/plano-exemplo.json
python3 scripts/resultado.py assets/plano-exemplo.json assets/resultados-exemplo.json
```

Use Python 3.9 ou posterior, sem dependências externas. O código de saída zero significa processamento concluído. Não o use como sinal de liberação. O identificador detecta divergência entre arquivos, sem provar a data do planejamento ou a autenticidade da evidência. Sem Python, confira os mesmos requisitos manualmente.

**Migração da V1.** Arquive a matriz antiga. Extraia o inventário e os IDs, reconstrua o plano a partir das regras e reexecute os casos sem evidência suficiente. Não deduza método integrado, persistência ou resultado da regressão de um texto livre. O formato antigo em arquivo único não gera parecer V2.

## Campos do plano

- Use `formato` numérico 2, `objetivo`, `inventario` com inclusões e exclusões, `escopo` igual a `completo` ou `parcial` e lista `casos`. Marque parcial se faltar inventário ou se o pedido for um recorte. Diferencie profundidade do trabalho e escopo realmente coberto.
- Por caso, preencha `id`, `perfil`, `condicao`, `jornada`, `esperado`, `canal`, `tipo`, `essencial` e `persistencia`. Os dois últimos são booleanos. Detalhe ações reproduzíveis no registro de execução. Marque essencial o que comprometeria uso central, integridade, privacidade, cobrança ou outro requisito crítico.
- Use `principal` para o resultado útil entregue, `recuperacao` para retorno após erro, repetição ou interrupção e `apoio` para demais verificações. Para prontidão global, exija ao menos um caso essencial principal e um de recuperação, além de todos os demais essenciais inventariados. Abrir a página ou entrar na conta é apoio quando a missão real vem depois. Para função sem estado, exercite entrada inválida seguida de entrada válida.
- Use o canal efetivo de consumo — `interface`, `cli`, `api`, `evento`, `biblioteca`, `dispositivo` ou `outro` descrito no inventário. Não troque o canal para aproveitar um teste mais fácil. Em jornada de interface, verifique também o efeito por serviço ou banco quando possível. Marque persistência para todo efeito que deva durar após fechar, reabrir ou consultar de novo.

## Campos dos resultados

- Informe `plano_sha256`, `versao`, `ambiente` e lista `casos`. Cada ID entra uma vez. A ausência gera pendência. Resultados sem plano ou IDs repetidos exigem conciliação. Registre retestes do mesmo cenário no histórico sem aumentar a quantidade de casos.
- Para `estado` igual a `passou` ou `falhou`, informe `observado`, `evidencia`, `canal` efetivo e `metodo`. Use `integrado` quando o caminho previsto funcionou de ponta a ponta no ambiente informado, inclusive sandbox oficial se for o alvo previsto. Para substituições isoladas, use `simulado` ou `unitario`. Teste interno pode usar canal `unidade`. Uma verificação complementar não encerra o caso exigido. Não extrapole resultados de sandbox para operação real.
- Registre uma referência revisável em `evidencia`, como nome de teste e saída, captura identificada ou trecho de log sanitizado. Confronte o observado com o esperado e abra a referência antes de marcar a revisão. Separe assistência, emulação, aparelho físico e simulação. Um texto genérico não comprova o efeito.
- Para `bloqueado` ou `pendente`, informe `motivo`. Em falha ou defeito ainda sem reteste, mantenha `defeito` e `gravidade` de P0 a P3. Use o mesmo ID de defeito em todos os casos da mesma causa. Mantenha a maior gravidade ainda aberta em qualquer cenário. Não ignore intermitências por uma execução bem-sucedida.
- Se o plano exige persistência, documente em `persistencia` uma verificação separada após retorno. Em caso de perda confirmada, registre também o caso como falha com ID de defeito e gravidade.
- Para um reparo, mantenha `defeito`, `gravidade` e `correcao` com `antes`, `mudanca`, `reteste` e `regressao`. Cada verificação de persistência, reteste ou regressão é um objeto com `estado` e o par `observado` e `evidencia` ou, se não executada, `motivo`. Reteste o cenário original e uma variação ou fluxo vizinho. Falha em qualquer verificação invalida o sucesso. Verificação ausente ou bloqueada não encerra o reparo. Preserve o registro anterior se ainda não houve nova execução.
- Para a `revisao` final, use `tipo` igual a `independente` ou `propria`, `registro` com a base da conferência e três booleanos — `inventario_conferido`, `evidencias_conferidas` e `risco_relevante_aberto`. Compare a lista de defeitos abertos com a rodada anterior, incluindo os casos omitidos. Não assinale conferência se houver contradição entre texto, estados, artefatos, regras ou versão.

## Emitir dois resultados

Primeiro, informe se a tarefa solicitada foi comprovada, falhou ou ficou inconclusiva, mesmo em um recorte. Depois avalie a prontidão global na ordem abaixo.

1. **Reprovado para produção** se houver P0 ou P1 sem solução verificada ou falha essencial, mesmo com escopo parcial.
2. **Validação insuficiente** se faltar cobertura essencial, canal correto, retorno aplicável, revisão, inventário, evidência confiável ou se houver incerteza relevante. Inclua aqui um escopo parcial sem bloqueador confirmado.
3. **Aprovado com ressalvas** apenas após avaliar as pendências menores fora do essencial e explicitar impacto residual e contorno.
4. **Aprovado para produção** apenas após conferir pessoalmente os critérios, evidências e inventário completo sem riscos relevantes em aberto. O consolidador só sinaliza critérios registrados atendidos. Não interpreta imagens ou linguagem natural nem identifica funções omitidas do próprio plano. Havendo divergência, preserve o risco, retifique o registro e refaça a conferência. Nenhum parecer autoriza publicação.

## Entregar

Abra com o resultado, quem foi afetado e o risco mais importante. Mostre versão inicial e final, ambiente, perfis, alcance, exclusões e o que depende de decisão. Separe o que a pessoa conseguiu fazer sem ajuda do que só foi comprovado tecnicamente. Informe cobertura dos planejados, aprovação entre executados, pendências, bloqueios, defeitos únicos e ocorrências por tentativas. Sem execução, declare ausência de amostra.

Para cada falha, identifique ID, gravidade, passos, esperado, observado, impacto, causa confirmada ou hipótese, evidência, alteração e retestes. Registre melhorias propostas à parte. Inclua comandos reproduzíveis, arquivos modificados, revisão própria ou independente e medições com unidades, amostra, condições e variação. Remova segredos, dados pessoais e identificadores de clientes. Revise a privacidade de capturas, vídeos e traces antes de compartilhá-los.
