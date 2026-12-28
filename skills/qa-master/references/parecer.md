# Consolidar resultados

Planeje cada caso com um ID estável, uma jornada, o canal, o risco e uma condição observável de sucesso. Marque como essencial uma falha que inviabilizaria o uso central, a integridade dos dados, a cobrança ou a privacidade. Defina isso antes da execução. Adicione achados exploratórios. Mantenha um ID por cenário e ambiente relevante. Retestar o mesmo cenário atualiza seu resultado final. Preserve o histórico à parte.

Use o formato abaixo com dados reais da execução. Os valores ilustram a estrutura.

```json
{
  "versao": "build de teste 43",
  "ambiente": "local, Chromium, 390 × 844, toque emulado",
  "escopo": "parcial",
  "casos": [
    {
      "id": "PED-01",
      "jornada": "Salvar um pedido após toque duplo",
      "canal": "interface",
      "essencial": true,
      "estado": "passou",
      "gravidade": "P1",
      "evidencia": "Pedido único após recarregar, teste salvar_duas_vezes",
      "correcao": {
        "antes": "Dois pedidos em três de três tentativas",
        "mudanca": "Reutilização da chave da operação durante nova tentativa",
        "reteste": "Um pedido em cada uma das três repetições",
        "regressao": "Dois pedidos legítimos distintos ainda são aceitos"
      }
    },
    {
      "id": "PED-02",
      "jornada": "Confirmar assinatura em sandbox",
      "canal": "integracao",
      "essencial": true,
      "estado": "bloqueado",
      "motivo": "Sandbox de cobrança indisponível"
    }
  ]
}
```

- Use `passou` ou `falhou` com `evidencia`. Registre uma observação verificável e o caminho sanitizado do teste, captura ou log quando disponível. Inclua `gravidade` em toda falha. Só inclua `correcao` para uma falha resolvida com os quatro campos verificados. Um sucesso sem defeito anterior dispensa ambos.
- Use `bloqueado` para impedimento concreto e `pendente` para o que falta rodar. Informe `motivo`. Conserve a gravidade de defeitos anteriores sem reteste. Nunca marque uma tentativa intermitente como resolvida só porque passou na repetição. Em caso de falha ainda reproduzível, mantenha `falhou`.
- Use `interface` para jornadas visíveis. Identifique outros canais como API, carga ou unidade. Marque `parcial` para um recorte do produto ou inventário incompleto. Cobertura completa exige mapear todos os fluxos relevantes, inclusive lacunas. Declare exclusões e motivos.
- Gere um resumo com `python3 "<diretório da skill>/scripts/resultado.py" matriz.json`. A saída é Markdown. O código de saída informa se a entrada foi processada. Leia o parecer no texto. O script não executa testes nem verifica a autenticidade dos registros. Sem Python, aplique as regras abaixo manualmente.

## Decidir na ordem indicada

1. **Reprovado para produção** quando há P0 ou P1 sem resolução verificada ou um caso essencial falhou.
2. **Validação insuficiente** quando o escopo é parcial, falta cobertura essencial, não há casos críticos identificados ou nenhuma jornada essencial passou pela interface. Informe também se o recorte solicitado passou.
3. **Aprovado com ressalvas** quando todas as jornadas essenciais passaram e só restam pendências ou falhas menores fora delas.
4. **Aprovado para produção** quando o escopo completo passou com evidências revisadas e nenhum risco relevante aberto.

Calcule aprovação entre os executados por aprovados divididos por aprovados mais falhos. Sem execução, indique ausência de amostra. Informe cobertura dos planejados separadamente. Conte defeitos únicos por ID próprio, pois um defeito pode afetar vários cenários.

## Entregar

Abra com o resultado observado, o risco para quem usa o produto e a recomendação. Mostre ambiente, revisão inicial e final, escopo, jornadas, contagens e lacunas. Para cada defeito, dê ID, gravidade, passos, esperado, observado, frequência, causa confirmada ou hipótese, evidência, mudança e reteste. Identifique correções sem validação.

Relate comparações de desempenho com unidade, amostra, condições e variação. Liste arquivos alterados, comandos para reproduzir a suíte, revisão independente ou própria e riscos residuais. Remova segredos, dados pessoais e identificadores de clientes das evidências. Não anexe traces, vídeos ou perfis de sessão sem revisão de privacidade. Um parecer favorável não autoriza publicação.
