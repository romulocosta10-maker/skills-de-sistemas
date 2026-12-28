# Comparador de tempos pareados

Use [benchmark.py](../scripts/benchmark.py) com Python 3.9+ e biblioteca padrão quando o objetivo principal for a mediana das reduções de tempo por par. Para p95 como meta, dados correlacionados, vazão, custo ou precisão, preserve o estimador do plano e use a suíte adequada. O script é opcional e não aplica isolamento de rede.

## Montar um ensaio

1. Prefira a suíte local já existente. Se faltar um benchmark, crie no projeto uma fixture sintética ou sanitizada, um adaptador local, um plano versionável e uma verificação de regressão. Deixe um comando que rode a suíte com os pré-requisitos documentados. Use dados e saídas temporários, sem caminhos pessoais. Só execute código revisado e isolado, sem credenciais ou serviços reais.
2. Escreva um plano JSON por combinação de fluxo, volume, concorrência, ambiente e regime de cache. Registre a referência antes de editar. Ao fechar a candidata, preencha sua identificação antes de medir. Exemplo de formato com identificadores ilustrativos.

```json
{
  "cenario": "abrir-lista-1000",
  "ambiente": "local-release-v1",
  "cache": "quente",
  "base": "referencia-1",
  "candidata": "integrada-1",
  "entradas": ["lote-01"],
  "pares": 12,
  "limite_s": 30
}
```

   Omita `meta_pct` quando não houver meta percentual. Para uma meta combinada, informe um número entre 0 e 100, sem os extremos. Os planos antigos com esse campo continuam válidos. Fixe separadamente o menor benefício útil em unidades do fluxo. Um ganho detectável pode ser irrelevante para a pessoa.

3. Substitua as versões por identificadores imutáveis que o adaptador mapeie para artefatos locais. Use entradas únicas e equivalentes do mesmo estrato, pelo menos dois ciclos completos e pares em quantidade definida pelo plano. Cada ciclo passa por todas as entradas, alternando AB e BA por entrada. Se houver efeito de ordem ou diferenças entre entradas, analise os estratos antes de interpretar o agregado.
4. Escreva um adaptador Python que receba uma tarefa JSON pela entrada padrão. A tarefa tem `par` (começa em 1), `lado` (A ou B), `versao`, `entrada`, `cenario`, `cache` e `ambiente`. Selecione a versão e o ambiente de fato, restaure o estado, prepare o aquecimento ou a abertura fria e cronometre o intervalo contratado com relógio monotônico. Cada chamada é um novo processo. Para estado persistente, use uma sessão local controlada ou aqueça dentro de cada chamada. Defina o limite de parede por chamada incluindo preparação e limpeza.
5. Verifique a saída esperada, a contagem, a qualidade, o trabalho concluído e as regras de integridade. Emita apenas um objeto JSON UTF-8 por chamada. Use `ok` booleano, `tempo_ms` positivo e finito, e `assinatura` não vazia, como o SHA-256 dos dados canônicos. Para saídas variáveis, valide critérios fixos antes de assinar os invariantes. Registre medidas secundárias opcionais em `metricas`. Se falhar, emita `{"ok":false,"erro":"descrição sem dados privados"}`. Uma assinatura igual só comprova equivalência dos campos assinados. Não basta retornar uma constante ou o hash do dado de entrada.

## Conferir recursos sem criar uma segunda suíte

Quando uma intervenção puder deslocar custo, adicione ao plano apenas os tetos relevantes. Por exemplo, `"limites_metricas": {"ram_mb": 240, "erros": 0}`. Esses valores são ilustrativos. Use limites do produto ou medições da referência com tolerância justificada. Mantenha a unidade no nome. Use essa opção para medidas em que um valor maior representa maior consumo ou prejuízo.

Exija do adaptador valores medidos como `"metricas": {"ram_mb": 175, "erros": 0}` nos dois lados de cada par. O comparador rejeita uma métrica obrigatória ausente, negativa ou não finita. Ele informa o pico numérico por entrada e versão e sinaliza quando a candidata ultrapassa um teto. Sem teto, compare os valores manualmente. Uma métrica opcional omitida não equivale a zero. O script não coleta recursos automaticamente.

## Executar e revisar

Com a variável de ambiente `SKILL_DIR` apontando para a pasta que contém o SKILL.md, execute no projeto de teste.

```bash
python3 "$SKILL_DIR/scripts/benchmark.py" medir plano.json pares.jsonl --adaptador fluxo.py
python3 "$SKILL_DIR/scripts/benchmark.py" resumir plano.json pares.jsonl
```

- O primeiro comando cria um arquivo novo, grava o plano e os resultados brutos na ordem observada e imprime o resumo. Use outro nome para cada rodada. O segundo confere o mesmo plano, sequência e assinaturas e recalcula o resumo sem executar o adaptador. Ambos retornam código 2 em caso de erro. Código 0 indica uma série processada, inclusive quando há regressão.
- O comparador para na primeira falha, divergência de saída ou timeout e preserva os registros disponíveis. Não descarte essas falhas. Para medir taxas de erro, resistência ou saturação, use o gerador de carga do projeto e contabilize todas as tentativas. O timeout do adaptador não encerra automaticamente serviços descendentes. Isole e limpe os processos de teste.
- O resumo inclui mediana, desvio absoluto mediano (MAD), extremos, p95 e p99 por posto quando houver amostra, redução mediana pareada e por ordem, meta e intervalo conservador de pelo menos 95% para a mediana, baseado nos postos da distribuição binomial. Abaixo de seis pares não há intervalo bilateral finito por esse método. Seis pares ainda podem ter pouca precisão.
- O sinal é apenas temporal. O intervalo pressupõe pares independentes da mesma população e condições estáveis. Ele não detecta mudança de hardware, viés de desenho, dados fabricados, ruído sistemático ou regressões de custo. Inspecione o JSONL, valide a medição e os demais limites antes de atribuir um ganho. Um ganho negativo significa aumento do tempo.

## Interpretar alertas

- Confira `por_entrada`, `total_ms`, `picos_metricas` e `alertas`. A soma dos tempos representa o trabalho amostrado, não a duração de um lote paralelo nem o tráfego em produção. Uma entrada pouco frequente pode ser crítica mesmo sem afetar a mediana global.
- O comparador pede revisão se piorarem o tempo somado, a mediana pareada ou os percentis disponíveis, se o sentido do ganho se inverter entre AB e BA, se faltar amostra para o intervalo de algum estrato numa mistura ou se um pico superar o teto. Nesses casos, guarda o sinal agregado em `sinal_agregado` e destaca a revisão em `sinal_temporal`. Confira o ruído e os limites fixados antes de decidir. Um alerta descritivo isolado não prova regressão. A ausência de alertas não comprova equivalência.
- Examine entradas e ordens separadamente. Para populações heterogêneas, descarte a interpretação inferencial do intervalo agrupado. Verifique os critérios de cada cenário obrigatório com amostra adequada. Não mantenha intervenção com piora relevante ou lacuna crítica. Se a mudança de tempo for inconclusiva, preserve a referência.

## Experimentar o formato localmente

Use o [adaptador de exemplo](../scripts/exemplo_lote.py) e o [plano de demonstração](../assets/plano-lote.json) como ponto de partida. O exemplo inclui o custo de construir um índice, valida 1.000 respostas com uma chave duplicada de valor diferente, preservando a primeira ocorrência, e mede 12 pares. Ele serve para verificar a instalação e o formato do adaptador. Os tempos são exclusivos da demonstração.

```bash
python3 "$SKILL_DIR/scripts/benchmark.py" medir "$SKILL_DIR/assets/plano-lote.json" lote.jsonl --adaptador "$SKILL_DIR/scripts/exemplo_lote.py"
python3 "$SKILL_DIR/scripts/benchmark.py" resumir "$SKILL_DIR/assets/plano-lote.json" lote.jsonl
```
