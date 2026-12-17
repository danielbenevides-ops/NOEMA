# Plasticidade adaptativa · experimento #6

Hipótese experimental. Após uma mudança de associação, aprender com todos os sinais e depois reduzir o orçamento por saída pode preservar acurácia com menos atualizações. Não há pesos pré-treinados. Este simulador C++ é independente do runtime NOEMA. Nenhuma promoção para produção ou para o placar de 5.000×.

## Reprodução

Linux Oracle aarch64, kernel 7.0.0-1015-oracle, GCC 15.2.0, Lean 4.12.0. VM compartilhada. Executar em diretório de trabalho descartável.

```sh
g++ -O3 -Wall -std=c++20 bench.cpp -o bench
./bench 7100 128 3 > rerun.csv
python3 summarize.py rerun.csv > rerun-summary.csv
lean Bounds.lean
gzip -dc raw.csv.gz > archived.csv
sha256sum archived.csv
python3 summarize.py archived.csv | diff -u summary.csv -
```

SHA-256 descompactado de raw.csv.gz = f3ce7174304b2cb4d27331389fad4ce7b3bba14912b2d2aa6440450908ec5194. Os tempos variam. A sequência de shuffle pode variar com a biblioteca padrão. pilot.csv.gz registra o segundo piloto, sementes 6000–6031, uma repetição, antes da inclusão de matched. A primeira versão do piloto foi sobrescrita. As políticas anteriores permanecem na bateria final.

## Desenho

Cada semente gera 4.000 vetores de seis bits. Uma permutação oculta associa as entradas às seis saídas e é sorteada novamente a cada P passos. Cada previsão escolhe o maior peso, com desempate pelo menor índice. Só o avaliador usa a resposta limpa para contar acertos após 100 passos de aquecimento. O aprendiz recebe feedback com 10% ou 30% de inversão. Cada peso selecionado ganha ou perde uma unidade com saturação em ±16.

- full, sparse, rotating e leak reproduzem as quatro estratégias de fixed_budget.cpp. denseLeak atualiza os seis pesos e multiplica por 3/4 a cada oito passos, com truncamento para zero.
- reset e adaptive usam o primeiro detector global. Estimar o erro apenas com alarme zerado subestima o ruído. local usa somente a dívida individual de erros.
- guard incorpora erros altos na estimativa de ruído e zera o estado quando o alarme acumulado atinge 9.000. Atualiza seis pesos nos primeiros 24 passos ou com peso vencedor abaixo de oito. Depois atualiza só o vencedor. matched mantém o mesmo detector com seis atualizações. guardDense adiciona esquecimento periódico a matched. Os alarmes dependem das previsões de cada política.
- Pré-geração fora do cronômetro. Ordem aleatória com semente 7331. Tempo inclui previsão, avaliação, decisão, reinicializações e atualização. As atualizações contam incrementos e decrementos, com decaimentos e reinicializações registrados separadamente. Mediana das três repetições e depois mediana entre sementes. O relatório calcula diferenças pareadas em pontos percentuais contra denseLeak e intervalo normal aproximado de 95% entre sementes, sem correção por comparações múltiplas.

## Resultados reservados

| P | Ruído | guard | denseLeak | Atualizações guard por saída | ns guard / denseLeak |
|---|---|---|---|---|---|
| 100 | 10% | 94,74% | 93,79% | 2,18 | 7,07 / 5,51 |
| 100 | 30% | 82,83% | 86,80% | 2,35 | 7,80 / 5,51 |
| 1000 | 10% | 99,64% | 99,53% | 1,12 | 7,18 / 5,51 |
| 1000 | 30% | 97,65% | 95,05% | 1,19 | 7,32 / 5,51 |

guard perde em tempo nos quatro cenários. No regime rápido com 30% de ruído perde 3,97 pontos em média e até 6,21 pontos numa semente. No regime lento com 30% sobe de 86,44% em adaptive para 97,65%. A redução de operações não basta para acelerar o kernel nesta dimensão.

Bounds.lean demonstra o orçamento por passo e acumulado, a condição estável e os limites de saturação de pesos e taxa usando inteiros matemáticos. lean.txt registra axiomas. Não há prova de equivalência com C++, de acurácia ou de tempo. O estudo mede adaptação sintética e não estabelece inteligência geral.
