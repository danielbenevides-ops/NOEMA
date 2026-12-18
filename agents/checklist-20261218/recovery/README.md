# Recuperação de previsões obsoletas

Em Python 3 com biblioteca padrão, execute `python3 -B test.py` para o teste determinístico e `python3 -B run.py caminho.csv` para a reprodução. A entrada inclui file, i, y, p32, p64, m32, m64. O detector usa y, p32 e p64 com atraso e ignora margens. Cada arquivo é ordenado pelo índice i e reinicia todo o histórico. A unidade de tempo é uma linha amostrada, não um byte do arquivo.

## Hipótese

Quando a previsão de p64 passa a chegar obsoleta, escolher p32 após evidência acumulada deve superar tanto o uso exclusivo de p64 quanto a mesma quantidade de trocas em instantes deslocados. Um erro comum aos dois módulos pode invalidar esse mecanismo.

## Protocolo

- Após as 32 primeiras linhas de cada arquivo, um dos dois blocos de cada par completo de 96 + 96 linhas é sorteado para falha. A cauda incompleta permanece saudável. Arquivos com menos de 224 linhas não têm falhas. São 16 sorteios sucessivos com RNG 1843, repetidos em dois cenários.
- Em stale, p64 recebe o valor original de 17 linhas antes durante a falha. Em shared, ambos recebem valores antigos. Em clean, nenhum falha. A máscara só participa da simulação e pontuação.
- Antes de escolher no passo t, o último feedback disponível é o de t−8. O controlador usa p32 quando a diferença entre acertos da reserva e da principal nas últimas 32 observações disponíveis é de pelo menos cinco. O detector é programado. Ele depende de ambas as previsões para aprender os erros e não economiza consultas.
- main desliga o controlador, backup sempre usa p32, gated aplica a política. shifted desloca as decisões circularmente por arquivo e sorteio com RNG 501. Esse controle retrospectivo preserva a frequência de decisões e não é uma política online executável.
- As taxas são percentuais globais por posição sobre os sorteios. gain_pp compara gated com main em pontos percentuais. tpr mede uso de p32 durante falha. fpr mede uso fora de falha, inclusive a recuperação tardia após restabelecimento e trocas que ainda possam beneficiar a acurácia. null indica denominador vazio. Os sorteios reutilizam arquivos e não representam 16 conjuntos independentes.

Na fixture de 800 linhas, ambos os módulos são perfeitos sem falha. Com falha isolada, gated marcou 95,219% contra 52% de main, 75,664% de shifted e 100% de backup. Houve 23,137% de falsos alarmes nas posições saudáveis do fluxo misto. Sob falha comum, o ganho foi zero. Essa fixture valida temporização e isolamento, sem demonstrar desempenho na NOEMA real. As políticas não alteram os checkpoints ou a execução ativa.

## V2 · cópias exatas sem atraso conhecido pelo detector

Execute `python3 -B test_v2.py` e `python3 -B v2.py caminho.csv` com run.py presente. Em cada canal, o detector procura uma janela idêntica aos seis últimos bytes, incluindo a previsão corrente, terminada entre 1 e 32 passos atrás. Exige pelo menos três bytes distintos na janela. Não usa rótulos, atraso verdadeiro ou máscara. Se ambos os canais disparam, o sistema se abstém. Se apenas a principal dispara, escolhe a reserva. v1 usa exatamente os mesmos dados e máscaras, com atraso de retorno de oito passos como antes.

v2 conta cada abstenção como zero acerto e selective divide os acertos apenas pela quantidade de respostas. coverage indica respostas por posição, fpr e tpr descrevem disparos na principal e reject_fault a fração das posições em falha com abstenção.

Controles de baixa entropia têm 800 passos, canais idênticos e corretos antes da intervenção. Ciclo binário perde todas as falhas devido ao critério de diversidade. Ciclo ternário saudável produz 99% de falsos alarmes, 1% de cobertura e 100% de acurácia condicional enganosa. Em um ciclo longo de período 128, a falha compartilhada gera abstenção em apenas 9,961% das posições afetadas. A cópia de um fluxo deslocado em 17 passos reproduz o trecho saudável só no início de cada bloco, pois ambos os trechos comparados depois estão deslocados. O valor da detecção literal não se sustenta em todos os regimes. Não promover.
