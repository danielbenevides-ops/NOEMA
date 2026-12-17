# Inventário para a migração a .noe · #21

Amostra conferida na [main em d48a606](https://github.com/danielbenevides-ops/NOEMA/tree/d48a606aac0e720804f2dc8ffd3b7d8bb7b1f9ce). Os caminhos abaixo partem da raiz desse commit. A inspeção foi estática e parcial. Ela não identifica uma distribuição 0.36 nem comprova quais serviços estão ativos.

## Núcleo de linguagem observado

| Fonte | O que existe | O que falta para expressar o componente em .noe |
|---|---|---|
| `language/noema_lang.py` | `Mind` usa a AST do Python. `sense` inicializa inteiros e `derive` combina constantes e nomes anteriores com soma, subtração e multiplicação. O hospedeiro atualiza entradas e recalcula sob demanda. | Para escrever o próprio interpretador, faltam texto, análise sintática, funções, coleções indexadas e travessia de grafos. O cache interno não fornece uma variável de estado temporal ao programa. |
| `language/compiler.py` | `compile_noe` gera uma lista intermediária e C++ que recalcula dependentes em ordem. O módulo também grava arquivos, compila e executa a demonstração ao ser importado. | Para compilar a própria linguagem, faltam estruturas para representar nós, validação, emissão de código e uma interface de artefatos. Definir estouro antes de comparar inteiros Python com `long long` assinado. Isolar a demonstração do compilador. |

[Arquitetura](../../docs/ARCHITECTURE.md) descreve `infer`, `verify`, `learn` e `evolve` como propostas. A representação tipada e as reescritas certificadas são objetivos. A leitura desses dois módulos não demonstra autocompilação.

## Experimentos e dependências externas

| Fonte | Operação observada | Recurso ausente ou fronteira recomendada |
|---|---|---|
| `genesis/genesis.cpp` | O alvo contém `x*y+x+y`, seguido de máscara de byte. O executor interpreta genomas de 24 bytes. | A expressão aritmética já cabe. Faltam máscara, XOR, registradores indexados, seleção de instrução e iteração limitada. Controlar sementes no hospedeiro. |
| `research/genesis-rsi/cycle028/trial.cpp`, `research/genesis-rsi/cycle035/bench.py` | Avaliação de programas arquivados e experimento com 12 tabelas de 65.536 entradas. | Faltam chamadas limitadas, tabelas de bytes e índices verificados. Manter geração do executável e cronômetro fora do candidato. |
| `evolution/micro.cpp` | Testa reassociação de somas com gerador de bits e acumuladores de 64 bits. | Faltam semântica modular explícita, deslocamentos, comparação e atualização entre passos. A validação independente deve permanecer externa. |
| `benchmarks/population.cpp` | Conta valores não negativos após alterações pontuais. | Faltam comparação, acesso indexado e transição atômica do valor antigo para o novo com atualização do contador. |
| `ascension/gguf.py`, `ascension/validate.py`, `ascension/rank.cpp` | Leitura binária, validação por biblioteca nativa e análise numérica de pesos. | Faltam buffers tipados, operações vetoriais e ponto flutuante definido. Fornecer dados por adaptador restrito, sem expor arquivos ou carregamento de bibliotecas a candidatos. |
| `ascension/model_probe.py` | Envia solicitações de inferência por HTTP. | Faltam texto e mensagens estruturadas. Reservar transporte e permissões ao hospedeiro. |
| `formal/Meta.lean`, `formal/Persistent.lean`, `formal/Language.lean`, `formal/Factor.lean` | Enunciados sobre limiares, atualização e identidades aritméticas. | Faltam predicados e resultados estruturados para expressar parte das funções. Vincular certificados às operações e aos tipos exatos. Manter Lean como verificador externo. |

## Ordem sugerida de validação

1. Fixar domínio numérico, erros e limites. Comparar resultados do interpretador e do código gerado nos extremos.
2. Testar decisões de limiar com comparações e seleção. Introduzir atualização explícita entre passos e conferir sequências contra uma referência independente.
3. Só então avaliar registradores e tabelas limitadas de Genesis. Deixar verificação, orçamento e permissões fora dos programas evoluídos, conforme [AGENTS.md](../../AGENTS.md).
