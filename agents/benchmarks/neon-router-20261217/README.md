# NOEMA Agents · vetorização e escolha de estratégia por erro observado

Experimento isolado da frente #6, dependente de ../plasticity-20261217/bench.cpp. Sem pesos pré-treinados. As tarefas sintéticas testam adaptação online. Não há alteração do runtime de produção, demonstração de AGI ou novo tópico certificado a 5.000×.

## Reprodução em ARM64

Usar checkout descartável da branch do PR, neste diretório. Linux Oracle aarch64 7.0.0-1015-oracle, GCC 15.2.0, Python 3, Lean 4.12.0, gzip e utilitários GNU. Executar `PATH=/opt/noema/lean/bin:$PATH sh reproduce.sh` na VM, ou `sh reproduce.sh` com lean no PATH. O script gera cabeçalhos e binários locais, verifica hashes, recalcula relatórios e repete os testes. Manter assert habilitado. Ordem de shuffle e geração pseudoaleatória dependem da biblioteca padrão. A segunda execução reproduziu os campos não temporais linha por linha. Tempos medidos em VM compartilhada sem isolamento de CPU.

## A · Fidelidade e velocidade

96 sementes de 9300 a 9395, 8 regimes, 16 políticas e 5 repetições aleatorizadas (ordem 1925). São 61.440 execuções cronometradas e 768 conversões de formato. Exclui a geração dos estímulos. Os primeiros 100 de 4.000 passos entram no tempo e ficam fora da acurácia. A unidade é ns por saída, seis saídas por passo. Cada linha pack registra uma única conversão por fluxo, compartilhada entre métodos. A razão com conversão soma esse tempo ao tempo do kernel, sem medir um pipeline completo. Os tempos incluem avaliação de acertos. O compilador pode eliminar contadores não usados no caminho cronometrado.

O gerador anterior usa permutações trocadas a cada 100, 173 ou 1.000 passos. O código −100 sorteia com reposição a cada 100 passos e admite entradas compartilhadas. Feedback com 10% ou 30% de ruído. Pilotos 8100–8115 usados para explorar hiperparâmetros, excluídos dos arquivos finais.

reference.py extrai o código escalar e insere observação dos estados. Para guard e denseLeak, em 768 fluxos por política, o teste compara o índice escolhido por saída antes da atualização, todos os 36 pesos depois de cada passo e os contadores finais. Em 6.144.000 passos no total não houve divergências. NEON usa seis pistas de oito bits, duas auxiliares mascaradas e desempate pelo primeiro índice. A representação de entrada usa bits 0/1.

- vguard contra guard deu 2,51–2,80× no kernel e 2,00–2,22× com conversão, pelas medianas pareadas. vdense contra dense deu 1,91–1,95× com conversão. vdense continua mais rápido que vguard.
- w16, w32, w48 e w112 usam janelas deslizantes. dual escolhe entre 32 e 112 pelo erro anterior. s60, s100 e s150 reduzem o histórico ao detectar excesso de erros. s0 desativa o disparo. inhibit2 e inhibit4 subtraem do peso de cada entrada parte do maior peso entre as saídas. meta alterna entre inhibit2 e w16.
- No regime 100 com 30% de ruído, inhibit2 atingiu 88,29% e vdense 86,82%. Com compartilhamento, inhibit2 caiu a 84,90% e vdense atingiu 86,80%. O detector coletivo s60 não resolveu o primeiro regime.
- report.csv apresenta medianas por semente seguidas da mediana entre sementes para tempos e razões. Os campos vs_* dividem o tempo da referência pelo tempo da linha. Diferenças de acurácia em pontos percentuais são pareadas por semente, com intervalo normal aproximado de 95% e pior diferença. Análise exploratória sem ajuste por multiplicidade.

## B · Seleção online

route.csv.gz contém 16.128 execuções. Sementes base 10500–10627, deslocamentos 0, 90000, 60000 e 30000 para os quatro fluxos. Três repetições com ordem aleatória de semente 3321. As transições reutilizam fluxos, portanto os cenários não são independentes. Todos os métodos recebem o mesmo formato já convertido.

Os modos 0–3 são vdense, inhibit2, w16 e w112. O modo 4 escolhe a menor soma dos erros observados até o passo anterior, com desempate pelo primeiro. Os modos 5 e 6 subtraem o mínimo e dividem por dois as diferenças a cada 256 e 64 passos respectivamente. Não usam período, rótulo limpo ou identificador de cenário para decidir. Todos os quatro candidatos continuam aprendendo e gerando previsões. O tempo inclui esse custo e a contagem de escolhas.

| Cenário | Ambiente | vdense | Modo 4 | Modo 5 |
|---|---|---:|---:|---:|
| 0 | Permutação, 100, 30% | 86,88% | 88,33% | 88,26% |
| 1 | Compartilhamento, 100, 30% | 86,79% | 86,67% | 86,64% |
| 2 | Permutação, 100, 10% | 93,84% | 95,36% | 95,36% |
| 3 | Permutação, 1000, 30% | 95,03% | 97,88% | 98,16% |
| 4 | 0 → 1 no passo 2000 | 86,90% | 86,85% | 87,40% |
| 5 | 1 → 0 no passo 2000 | 86,78% | 86,77% | 87,28% |

O modo 4 usa inhibit2 em 98,38% dos passos avaliados no cenário 0 e 3,43% no cenário 1. O modo 5 ganha cerca de 0,50 ponto nas duas transições, mas perde 0,15 ponto no cenário 1 e custa cerca de 9,0 ns por saída contra 2,1 ns de vdense. O ganho de velocidade da parte A não se transfere ao seletor. route_report.csv inclui o modo 6, uso de cada estratégia e diferenças pareadas contra o modo 0, com a mesma convenção de intervalo.

## Alcance formal

Arithmetic.lean trata a divisão com sinal no decaimento e limites condicionais de valores intermediários, incluindo janela de até 112 e inibição. Router.lean prova que a escolha tem perda mínima, que o desconto preserva ordem fraca e que os limites de perda são preservados. Os arquivos de axiomas listam propext, Quot.sound e, em algumas provas, Classical.choice. As provas não verificam o compilador ou as instruções ARM, nem estabelecem equivalência universal, acurácia ou aceleração. A equivalência observada das duas versões vetorizadas é um resultado de teste.
