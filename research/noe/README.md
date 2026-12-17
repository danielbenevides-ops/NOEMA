# Frente #21 · A NOEMA pode ser inteiramente escrita em .noe?

**Decisão experimental — adiar a reescrita integral.** Já vale migrar cálculos pequenos com entradas e saídas bem definidas. Preservar o código atual como referência executável. A linguagem ainda depende do Python até para ler o próprio programa. O protótipo desta pasta é isolado. Nenhum serviço passa a utilizá-lo.

Base examinada em [d48a606](https://github.com/danielbenevides-ops/NOEMA/tree/d48a606aac0e720804f2dc8ffd3b7d8bb7b1f9ce), mais as regras de decisão experimentais do [PR #20](https://github.com/danielbenevides-ops/NOEMA/pull/20). Não foi possível identificar o código exato da versão 0.36. O [inventário](inventory.md) é parcial. Não há denominador confiável para calcular uma porcentagem de migração.

## O que significaria 100%

1. **Agente.** Todo cálculo, memória, planejamento e orquestração mantidos pelo projeto em .noe. Listar separadamente as interfaces para sistema operacional, inferência e dispositivos.
2. **Ferramentas.** O analisador, compilador e interpretador também em .noe, com reconstrução independente de Python e teste de autocompilação. Documentar gerador nativo, bibliotecas e ferramentas de ligação restantes.
3. **Repositório inteiro.** Incluir também testes, experiências históricas, conectores e provas exigiria substituir ou formalizar o papel de cada dependência. Uma chamada externa a Python ou a C++ não conta como reescrita do componente. Manter a verificação independente em Lean e o controle de permissões fora dos programas evoluídos. Essa fronteira precisa constar de qualquer declaração de cobertura.

Nenhum dos três níveis foi alcançado. Não há medição de velocidade ou memória que justifique migração por desempenho.

## Três pilotos

| Programa | Dialeto | Resultado e dependência restante |
|---|---|---|
| [window.noe](window.noe) | Atual | Atualiza contagem e fração de confiança em uma janela de 32. A fila, o contexto e a gravação do próximo estado ainda são externos. |
| [rank.noe](rank.noe) | Atual | Calcula margens por multiplicação cruzada. A escolha pelo sinal ainda é externa. |
| [choose.noe](choose.noe) | Experimental | Decide entre três candidatos ordenados e indica revisão. O hospedeiro entrega sucessos, total e sinal de falhas de cada opção. Não inclui atenção inicial nem histórico. |

Contrato das decisões para cada opção com 0 ≤ sucessos ≤ total ≤ 32 e indicador de falhas em {0,1}. O chamador valida esse domínio. A confiança é (sucessos + 1)/(total + 2). Uma opção sinalizada precisa de confiança de pelo menos 13/20 para continuar elegível. Se todas forem inelegíveis, comparar todas. Descontar 3/20 de cada sinalizada e preservar a ordem de entrada em empate exato. Revisar quando todas estão sinalizadas.

[preview.py](preview.py) implementa um dialeto de laboratório com inteiros de 64 bits, comparações booleanas e expressão condicional que avalia apenas o ramo escolhido. Aritmética intermediária fora do intervalo gera erro. O C++ usa operações com detecção de estouro do GCC. A interface nativa exige linhas completas de inteiros representáveis em ordem de declaração. A execução recalcula o grafo a cada linha. Isso não preserva a atualização incremental nem os erros sob demanda do Mind. Usar somente com entradas de teste confiáveis. A versão oficial permanece intacta.

## Política numérica pendente

Nos 1.258.884 pares ordenados de contagens e indicadores, houve 3.830 empates exatos, 88 divididos pelo arredondamento binário e 15 mudanças de vencedor após a regra de elegibilidade e o desempate. Exemplo em que a ordem muda:

- A teve seis sucessos em oito tentativas e recebeu penalidade. Sua pontuação é 7/10 − 3/20 = 11/20.
- B teve dez sucessos em dezoito tentativas, sem penalidade. Sua pontuação também é 11/20.
- A regra racional escolhe A. Em Python, 0.5499999999999999 fica abaixo de 0.55 e B vence.

O domínio inclui combinações que podem ser inalcançáveis em históricos reais. Os 15 casos são uma diferença de contrato em duas opções, não uma estimativa da taxa de falhas do agente. Recomenda-se versionar a regra racional e testar sessões gravadas antes de adotá-la. Uma migração estritamente compatível deve manter o comportamento anterior até essa decisão.

## Evidências

- [72 sondagens](cases.json) de expressões, declarações e dependências. Mind e o emissor de representação intermediária aceitaram os mesmos 19 casos. Alguns casos são propositalmente inválidos. A contagem não é uma nota de qualidade.
- 10.000 grafos com 100.000 leituras concordaram entre Mind, protótipo interpretado e recomputação independente. Conferimos também as dependências emitidas pelo compilador atual. Não compilamos esses 10.000 grafos em C++.
- 2.114 transições de contadores e 4.096 eventos intercalados foram conferidos com históricos externos. O gerador C++ atual foi executado em 4.096 entradas da margem.
- 10.003 decisões do protótipo interpretado e compilado concordaram com uma referência de frações exatas. O teste verifica também a indicação de revisão. A referência aqui é racional, sem promessa de paridade com ponto flutuante.
- [Registro da execução](validation.txt) em x86_64. Os testes incluem extremos, estouro, expressão condicional e rejeição de entradas incompatíveis. Sementes 21036, 2101, 2121 e 21002.

## Reprodução a partir da raiz

Usar Python 3.12 com asserções habilitadas e g++ com C++17. A sondagem extrai apenas a definição do compilador original para evitar iniciar a demonstração na importação.

```sh
python3 -m research.noe.probe
python3 -m unittest discover -s research/noe -v
python3 -m research.noe.pairs
python3 -m research.noe.graphs
```

## Próximas decisões

1. Separar o benchmark da API do compilador oficial. Fixar gramática, ordem de avaliação, erros e contrato numérico, incluindo empates.
2. Reintroduzir a atualização incremental no dialeto tipado. Exigir paridade de resultados e erros nos dois caminhos e em ARM64, incluindo leituras parciais. Medir latência, memória e custo de compilação contra o código atual.
3. Adicionar estado explícito com transições atômicas, vetores limitados, acesso verificado e iteração com orçamento. Primeiro teste de saída desta fase será executar a fila de 32 elementos sem depender de uma fila Python.
4. Implementar funções, módulos, texto e mensagens com efeitos controlados. Validar um ciclo inteiro do agente em paralelo ao original, com as mesmas observações, testes de reversão e nenhuma diferença sem explicação.
5. Seguir o [plano de autocompilação](bootstrap.md). Avaliador independente, limites e permissões continuam externos. Só propor substituição do núcleo após revisão humana.
