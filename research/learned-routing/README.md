# Frente 5 — quando confiar na memória local?

A decisão que queremos aprender é se uma observação específica do contexto deve prevalecer sobre o padrão global. O [estudo comparativo](RESEARCH.md) explica a escolha. O experimento usa uma tabela supervisionada e uma única trajetória de estado por seletor. Não treina um modelo de linguagem.

## Resultado na Oracle ARM64

| Conjunto | Adaptativa do PR 15 | Apenas local | Seletor treinado | Diferença para local e IC 95% em pontos |
|---|---:|---:|---:|---:|
| 27 condições conhecidas, sementes novas | 79,24% | 79,30% | 82,07% | +2,77 [2,68 a 2,85] |
| 12 condições de famílias inéditas | 73,16% | 77,09% | 77,20% | +0,11 [0,04 a 0,19] |
| Apenas contextos estáveis | 86,16% | 96,54% | 94,83% | −1,71 [−1,75 a −1,66] |

O seletor supera a adaptativa anterior em 30 das 39 condições e todos os seis controles em 18. Na família estável, crescimento sem poda alcança 97,83%. O ganho de transferência sobre a memória local é pequeno e depende da composição da avaliação. Não promover a padrão.

## Protocolo

- A referência é a definição de Policy do [PR 15](https://github.com/danielbenevides-ops/NOEMA/blob/7bfdcfd9e06020bb49438bad07907cfc2ef2a9c1/research/single-policy-20261217/single.cpp). Reavaliamos os quatro controles nas mesmas sequências do novo método. Comparamos também o uso exclusivo da memória local e a escolha pela maior magnitude dos dois contadores, com empate local.
- Cada trajetória usa 16 contextos uniformes e 6.000 passos. A tabela de sinais aleatórios alterna com +1, sua inversão ou −1 nas famílias 0, 1 e 2. A família 3 alterna sinais em fases defasadas por contexto. A 4 mantém os sinais fixos e entra uma vez por ruído. Ruídos de 10, 25 e 40%, períodos de 137, 731 e 1.703 passos.
- Treino em 27 condições e sementes 41000–41099, com 16,2 milhões de observações. Antes de atualizar os contadores, cada desacordo gera um voto para o preditor que acertou o rótulo ruidoso. Empates de votos e células vazias usam a raiz. A regra depende de ruído simétrico abaixo de 50%. O sinal limpo nunca entra nos votos.
- A tabela congelada tem 240 entradas. O índice é (magnitude global limitada a 7 × 6 + magnitude local limitada a 5) × 5 + faixa da magnitude da média móvel global. Em routing.txt, 1 escolhe local e 0 global. Os contadores continuam aprendendo online, sem ajustar a tabela.
- Teste em 39 condições e sementes 51000–51299. Só o avaliador pontua com o sinal limpo, antes da atualização. Descartamos 500 passos iniciais. Cada método recebe 64.350.000 previsões pontuadas. local_calls é a porcentagem de escolhas locais, inclusive em caso de concordância. As demais taxas são acurácias percentuais.
- Médias por condição com pesos iguais. A família 3 pesa três vezes a família 4 no agregado inédito. Intervalos t descritivos pareados por semente, agrupando as condições antes de calcular a incerteza. Não medem incerteza sobre outras famílias de problemas.
- Estado por seletor de 312 bytes com a tabela, ante 328 para Policy. Não inclui contadores de treino, avaliador ou preenchimento externo. Houve custo adicional de treino. Igualdade de CPU e eficiência energética não foram avaliadas.

## Reprodução

Execute `bash reproduce.sh` com GCC, Python 3 e coreutils. O script treina do zero, verifica o SHA-256 dos dados brutos e compara a tabela e o resumo byte por byte. A VM usou GCC 15.2.0. Uma segunda compilação com `-O1 -fsanitize=undefined -fno-sanitize-recover=all` reproduziu os mesmos registros e a mesma tabela da compilação -O3.

Próximo teste recomendado. Fixar antes da avaliação uma regra de abstenção em favor da memória local para estados pouco observados. Separar validação e um novo teste com mudanças irregulares e ruído assimétrico. Medir custo por decisão e perda por família. A família estável deste relatório já orientou essa hipótese e não deve servir de confirmação independente.
