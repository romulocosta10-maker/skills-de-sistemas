# Histórico de versões

Cada skill tem sua própria numeração. As versões iniciais identificam o conteúdo na data de organização da coleção.

## 2026-12-28

### Otimização de Sistemas 2.0.0

- Meta percentual opcional e ganho mínimo definido pelo contexto de uso.
- Intervenções por risco, escopo limitado, até três agentes no total e três tentativas sem ganho suficiente por causa. Validação com a QA Master nos fluxos afetados e reversão seletiva.
- Comparação por entrada, totais, alertas de piora e tetos de recursos medidos pelo adaptador.
- Exemplo com chaves duplicadas, verificações de equivalência e novos [testes do comparador](tests/test_benchmark.py).

### QA Master 2.0.0

- Primeiro uso sem pistas técnicas, cinco perspectivas, seis frentes coordenadas e revisão final em contexto limpo.
- Modo completo por padrão, aprofundamento por risco, análise de regras, barreiras de uso e critérios de parada para correções.
- Roteiros adicionais para produtos gráficos e sem tela. Conferência do canal nativo por cenário.
- Mudança incompatível no consolidador. Separação de plano e resultados, persistência, reteste e regressão com estados explícitos. Consulte a [migração](skills/qa-master/references/parecer.md).
- Dois exemplos JSON e testes de regressão em [test_qa_master.py](tests/test_qa_master.py).

### Versões iniciais

- **QA Master 1.0.0** — Inclusão dos sete arquivos da versão instalada em `skills/qa-master/`.
- **Otimização de Sistemas 1.0.0** — Registro da versão existente em `skills/otimizar-sistema/`, sem mudanças no conteúdo.
