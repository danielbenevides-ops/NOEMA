# Agenda científica NOEMA · transferência de regras temporais · #6

## Decisão

Manter a biblioteca como experimento. Separar a função aprendida do endereço temporal ajuda quando a função se repete. Obrigar a reutilização prejudica a novidade. Permitir uma nova regra com penalidade de dois erros reduz a perda, ainda com regressões. Não promover para o núcleo. Nenhum resultado conta como 5.000×, inteligência geral ou novidade científica estabelecida.

## Revisão cruzada do GitHub em 17/12/2026

Leitura de código, relatórios e dados nos pontos indicados. A reanálise numérica independente abaixo cobre Genesis 032. Os outros resultados dos PRs são relatos dos respectivos autores.

| Frente | Evidência | Hipótese e teste que pode derrubá-la |
|---|---|---|
| [Genesis 032](https://github.com/danielbenevides-ops/NOEMA/blob/f66b7c480a1e44998e6b503621e5105ae6bd8883/research/genesis-rsi/cycle032/selector.jsonl) | 14 tarefas × 64 sementes pareadas. Controle e seletor resolvem 888/896. Três ganhos, três perdas. Trabalho interpretado de 22.310.052.864 contra 22.713.503.940, mais 9.724.178.612 de pilotos. | Reutilizar pilotos como tentativas úteis e interromper candidatos cedo. Comparar com operador fixo em famílias inéditas, mesmo orçamento total, falhas cobradas. Se o custo marginal observado persistir, nem infinitas reutilizações pagam o piloto. |
| [PR 10](https://github.com/danielbenevides-ops/NOEMA/blob/cea461774f465eae96333c26ea1c1dfc75bc89e3/metacognition/CYCLE14.md) e [PR 12](https://github.com/danielbenevides-ops/NOEMA/blob/3e5198497d758f90b152db5332874ad1b4e6a302/reproduce/MULTITASK.md) | Política conjunta sem substituições no ciclo 14. Reinício fixo na geração 2 lidera naquele painel. Comparação multitarefa anterior tem ganhos instáveis. | Comparar eliminação sucessiva, stale8 e reinício 2 com teto 3712. Separar tarefas por família antes de treinar. Reportar soluções exatas por segundo, custo de seleção e arrependimento por família. |
| [Ascension 13](https://github.com/danielbenevides-ops/NOEMA/blob/11c386e090a28238be45787367d30e610a9b505b/ascension/INTERACTIONS.md) | Janela de 24 não contém a entrada de atraso 27. O registro de 96 bits resolve a recuperação simples. | Dar a todos os métodos o mesmo acesso a 96 posições. Medir se uma abstração sobrevive à troca de endereço. Este diretório implementa uma versão restrita desse teste. |
| [Native 14](https://github.com/danielbenevides-ops/NOEMA/tree/df805073bee999032029fbf7837d13f765f38c82/research/neural-memory-2026-12-17) | Arquivo de protótipos sintéticos Native e memória neural. | Comparar em fluxo com colisões, distribuição alterada e abstenção. Cobrar construção do índice, bytes, consultas e correções. Rejeitar se a vantagem desaparecer com o mesmo orçamento de memória. |
| [Status 11](https://github.com/danielbenevides-ops/NOEMA/blob/b6905ff3e3bfc7d45e300e0f78e9dcb29c8c6604/docs/STATUS.md) e [Agents 9](../benchmarks/neon-router-20261217/README.md) | Medidas de trabalho e tempo têm significados distintos. Quatro especialistas ativos por passo custam mais que o controle. | Executar o especialista líder com auditoria aleatória dos demais. Controlar viés de observação e cobrar atualização de estados inativos. Exigir melhoria frente ao melhor especialista fixo com mesmo acesso aos dados. |

A auditoria verifica os pares de sementes, separação de pilotos e soma de custos. Não executa o gerador Genesis. Usar um checkout com o commit disponível e Node.js. O relatório foi gerado pela função audit em V8.

```sh
git show f66b7c480a1e44998e6b503621e5105ae6bd8883:research/genesis-rsi/cycle032/selector.jsonl > selector.jsonl
node audit.mjs selector.jsonl | diff -u audit.json -
```

## Experimentos na VM

Em diretório descartável, Linux Oracle aarch64, GCC 15.2.0, Python 3.14, Lean 4.12, CPU compartilhada. Executar `PATH=/opt/noema/lean/bin:$PATH sh replay.sh`. Arquivos brutos gzip com hashes do conteúdo descompactado. Repetição dos dois executáveis confirmou os primeiros doze campos. Os tempos variam. Usar libstdc++ equivalente para repetir a ordem de shuffle.

Fluxos de bits pseudoaleatórios independentes. Cada preditor vê x[t], x[t−1] e uma posição d escolhida entre 2 e 95. Essa estrutura é dada pelo pesquisador. Para cada d o algoritmo conta votos por célula de uma tabela de oito bits e escolhe a menor perda. O controle aprende livremente qualquer uma das 256 tabelas com os mesmos dados de destino. Desempate pelo primeiro candidato visitado. Não há rede pré-treinada nem descoberta autônoma da estrutura de três entradas.

A fonte usa d=11, 512 exemplos com 10% de inversões. As seis funções são recuperação, dois XORs, multiplexador, maioria e c XOR (a AND b). As quatro primeiras retomam a família do PR 13 com deslocamento local zero. O destino usa d uniforme aproximado entre 27 e 95. Treino com 32 ou 128 rótulos ruidosos. Teste congelado de 1536 posições limpas, após intervalo de 16 passos para simular entrega tardia em lote. As janelas podem compartilhar bits do histórico. Não é um teste contínuo de atrasos variáveis. O avaliador conhece a verdade, o ajustador recebe só os votos ruidosos.

1. raw.csv usa 64 blocos de seis tarefas, RNG 148000 + 6×bloco + tarefa, ordem 17481. shift=0 repete a função e shift=1 passa para a próxima função ciclicamente. Modos 0 mantém tudo, 1 reaprende, 2 preserva a tabela e busca o endereço, 3 adiciona dois votos por célula a favor da tabela anterior. Com 32 rótulos e ruído 10%, o modo 2 passa de 98,38% a 57,68% entre cenários. O controle passa de 90,02% a 91,05%. A tabela fonte é específica da tarefa, um privilégio removido no segundo ensaio.
2. library.csv usa 64 novos blocos com RNG 298000 + bloco e ordem 9831. Cada bloco treina as seis tabelas e não fornece identidade da tarefa ao seletor. shift=0 usa funções conhecidas. shift=1 sorteia tabelas ausentes das seis funções verdadeiras e que dependem de c. Podem repetir entre sorteios. Modos 0 reaprende, 1 limita a busca à biblioteca, 2 também permite a tabela livre por dois erros adicionais na função objetivo. Essa penalidade é uma escolha experimental, não uma constante estimada ou certificada.

## Segundo ensaio · acurácia média

| Tabela | Ruído | Exemplos | Livre | Biblioteca | Com saída | Diferença da saída contra livre em pontos, IC 95% |
|---|---:|---:|---:|---:|---:|---|
| Conhecida | 10% | 32 | 89,41 | 96,74 | 96,44 | +7,03 [5,70, 8,36] |
| Conhecida | 10% | 128 | 100 | 100 | 100 | 0 |
| Conhecida | 30% | 32 | 56,08 | 62,15 | 60,06 | +3,98 [2,69, 5,28] |
| Conhecida | 30% | 128 | 85,75 | 94,13 | 90,80 | +5,05 [3,89, 6,21] |
| Inédita | 10% | 32 | 86,24 | 60,18 | 84,87 | −1,36 [−2,05, −0,68] |
| Inédita | 10% | 128 | 99,83 | 67,22 | 99,80 | −0,03 [−0,09, 0,03] |
| Inédita | 30% | 32 | 61,95 | 52,71 | 58,37 | −3,58 [−4,46, −2,69] |
| Inédita | 30% | 128 | 84,96 | 59,95 | 84,34 | −0,62 [−1,03, −0,21] |

Análise exploratória. Cada diferença é pareada por bloco após média das seis tarefas. Intervalos t aproximados com 63 graus de liberdade, sem correção de multiplicidade. As três repetições com ordem aleatória servem para tempo, não triplicam a amostra. results.csv inclui pior bloco. Sob mistura dos dois cenários com 32 exemplos e 30% de ruído, a fração de regras conhecidas para ganho médio positivo da saída é estimada em 3,575/(3,575+3,9846) ≈ 47,3%. É uma interpolação destas médias, sem garantia externa.

O ajuste das seis fontes custa mediana de 381,28 µs por biblioteca, cobrado uma vez por bloco. Os tempos de destino incluem ajuste, predição e avaliação, sem geração do fluxo. Com 32 exemplos e 10% de ruído o modo 2 leva 7,36 µs contra 5,96 µs do controle. Ganho em acurácia não implica aceleração. O custo da fonte é repetido nas linhas para rastreabilidade, nunca somado por linha.

Transfer.lean prova a escolha ótima local entre dois custos, a fixação do voto por penalidade maior que a amostra e uma implicação aritmética do limite de dois erros. Nada disso limita perda no teste. Não há prova do executável.

## Literatura e próxima hipótese

- [DreamCoder](https://arxiv.org/abs/2006.08381) motiva reaproveitar abstrações. Aqui só se reutilizam tabelas. Próximo teste deve comparar também uma biblioteca aleatória de igual tamanho, regras compostas e famílias com posições locais desconhecidas.
- [Darwin Gödel Machine](https://arxiv.org/abs/2505.22954) explora um arquivo de agentes com auxílio de modelo fundacional. O NOEMA pode avaliar diversidade comportamental dos programas arquivados separadamente do mecanismo que propõe mudanças. Não inferir que o mesmo desempenho emerge do zero.
- [Hyperband](https://arxiv.org/abs/1603.06560) inspira cortes sucessivos em Genesis. Verificar primeiro se a ordenação inicial prediz o sucesso final. Medir quantos vencedores seriam eliminados.
- [Joulani, György e Szepesvári](https://proceedings.mlr.press/v28/joulani13.html) motivam tratar o atraso como parte do protocolo. Variar atraso e testar mudanças de regra no meio da sequência, sem liberar rótulos futuros.

Hipótese prioritária para o próximo ciclo. Usar evidência preditiva anterior a cada atualização para decidir se a biblioteca ainda é útil. Separar validação de treino, incluir opção de abstenção e cobrar todas as consultas. Antes de rodar, fixar margem de não inferioridade em 1 ponto nas funções inéditas e exigir ganho positivo nas conhecidas, com incerteza simultânea. O modo 2 atual já falha nesse critério exploratório.
