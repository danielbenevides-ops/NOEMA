# Síntese limitada de um seletor · NOEMA

A hipótese é que uma regra curta sobre margens e classes de bytes supere escolher
p64 ou a maior margem. Este ensaio opera sobre previsões congeladas dos modelos
nativos. Não modifica pesos ou produção.

Rode `python3 -B test.py` para a fixture e `python3 -B run.py fit.csv teste.csv`
para a avaliação, com CSV de cabeçalho `file,i,y,p32,p64,m32,m64`. Os dois
arquivos precisam conter nomes de fontes disjuntos. O guardião detecta nomes
iguais e duplicatas de posição, mas não detecta cópias com outro nome.

A regra escolhe p32 se a expressão abaixo for positiva, senão p64.

```
m32 - k*m64 + (abs(m32)+abs(m64))*(w*u + z*v)
```

u e v são as diferenças entre os indicadores de p32 e p64 para espaço
(tabulação, LF, CR ou espaço ASCII) e alfanumérico ASCII. O espaço de busca
é o produto 7 × 5 × 3 de RULES. A regra de maior margem é (1,0,0). Não há
execução dinâmica de programas. A síntese maximiza acertos no ajuste, depois o
pior ganho absoluto entre arquivos, depois prefere expressões mais simples
e a ordem lexicográfica. Posições com predições iguais contam para acertos e
tamanho, mas dispensam cálculo da expressão.

Dentro de fit, os arquivos ordenados nas posições 0, 3, 6, ... vão para
validação. O restante serve para ajuste. Apenas uma candidata passa para
validação. A regra precisa superar as duas referências por pelo menos dois
acertos totais e não perder para p64 em nenhum arquivo de validação. Caso
contrário usa p64. O limiar é heurístico e não equivale a um teste estatístico.
O teste só é aberto após congelar a decisão. A regra rejeitada também é
pontuada para diagnóstico, sem usar o resultado para trocar de política.

O JSON contém files e comparisons em ordem de fases (files separa ajuste,
validação e teste). comparisons conta avaliações de expressão em desacordos
na seleção e no teste instrumentado. ms registra tempo de parede da carga
e seleção, e depois da leitura e pontuação de teste. Não inclui gerar os
CSV, inferir nos dois modelos nem imprimir o JSON. hits.deployed_sim representa
a decisão simulada, delta_hits compara com p64 e maior margem nessa ordem.
worst_vs_p64 é o menor delta absoluto em acertos entre arquivos de teste.

Em Python local a fixture com 3.996 linhas de ajuste mais validação passou
os testes de aceitação e rejeição, isolamento de teste e sobreposição de
arquivos. Ao inverter só os rótulos do teste, a política continuou aceita
e caiu de 1.332 acertos para zero. Trata-se de um contraexemplo à garantia
de transferência, não de uma estimativa de precisão no corpus real.
