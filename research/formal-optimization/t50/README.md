# NOEMA T50 — Quando é possível evitar a leitura de um prefixo?

Estudo exploratório de transformações determinísticas sobre oito estados na Oracle ARM64. O efeito medido é sobre a execução de sequências já residentes em memória. Não medimos treinamento, inteligência geral, inferência de uma rede neural ou tempo total da NOEMA.

## Resultado central

Para 262.144 operações sem reset explícito, com transformações não injetivas, a razão mediana entre a referência mais rápida por lote e a composição reversa foi **116,93×** (quartis observados 109,15–120,30, 15 de 15 vitórias). A 4.096 operações, foi 10,29×. A 160, caiu para 0,65×. No controle de permutações longas foi 0,60×. A distribuição e o tamanho mudam a decisão.

O maior ganho contra uma tabela simples foi 3.309,73× com resets frequentes. Na mesma condição a razão contra a melhor referência foi **0,88×**. Nesse caso já existe uma busca especializada pelo último reset. Usar apenas a tabela para declarar avanço geral seria enganoso.

## Método e hipótese

Se q representa a função do sufixo já visitado e b o bloco imediatamente anterior, a atualização é q ← q ∘ b. Começamos com a identidade. Uma tabela de 4.096 linhas por oito bytes resume quatro códigos de três bits. A instrução NEON de consulta em vetor calcula as oito saídas em paralelo. Quando mínimo e máximo são iguais, qualquer entrada leva ao mesmo resultado. Uma operação de reset explícita é suficiente, mas uma composição de operações distintas também pode sincronizar.

Para um sufixo sincronizante de comprimento d, a busca livre lê no máximo min(n, 4⌈d/4⌉) operações se o corte cabe em blocos completos, tratando o resto escalarmente. Sem sincronização o custo é linear. Em uma sequência de permutações, nenhuma composição perde informação. Isso impede esse corte específico, sem excluir outras otimizações.

[T50.lean](T50.lean) contém 50 resultados, incluindo lemas auxiliares, condições necessárias e consequências de leis conhecidas. Não reivindicamos 50 descobertas inéditas nem ganhos multiplicáveis. O teorema 15 liga a composição reversa com parada à execução sequencial no modelo funcional. O 14 exige que o teste nunca declare constante uma função não constante. O 19 explica o controle negativo. Os resultados 36–45 motivam cortes restritos a estados alcançáveis, ainda sem avaliação empírica. [Dependências verificadas](axioms.txt). A implementação C++, a carga da tabela, as instruções NEON e o compilador ficam fora da prova.

## Protocolo

- [Suffix.cpp](Suffix.cpp) usa busca livre. [Bounded.cpp](Bounded.cpp) examina até 128 operações a partir do fim e aplica o resumo ao resultado do prefixo processado para a frente. O limite foi escolhido após a primeira experiência. A segunda usa outras sementes, portanto o contraste entre versões é descritivo.
- Referências no mesmo lote incluem tabela por operação, busca NEON do último reset explícito com execução escalar do restante e tabela de quatro operações em ordem direta. O comparador mais rápido é escolhido retrospectivamente em cada lote. Não representa um seletor implantado.
- Cada executável testa todos os comprimentos de 0 a 6 sobre sete símbolos e os oito estados iniciais, totalizando 1.098.056 pares por executável. A validação longa compara vetores de saída inteiros. O programa termina com erro se divergir. Uma reexecução escalar independente em outra máquina conferiu as 360 somas dos lotes.
- Cada versão tem 12 condições e 15 lotes novos por condição. Cada método executa cada sequência uma vez. Os quatro métodos compartilham as entradas e alternam a ordem. O estado do cache pode favorecer métodos posteriores. A geração, verificação e construção da tabela em compilação estão fora do cronômetro. Para 160, 4.096 e 262.144 operações, os lotes têm 6.553, 256 e 16 sequências. Os tempos muito curtos com 16 sequências são sensíveis a ruído. VM compartilhada, sem isolamento de CPU ou controle de frequência.
- Modo 0 sorteia os sete códigos com reset explícito em aproximadamente 1/7. Modo 1 usa permutações com reset de probabilidade 1/1.024. Modo 2 usa somente as permutações 0, 1, 4 e 6. Modo 3 usa os seis códigos exceto o reset, incluindo os não injetivos 3 e 5. Os códigos não são os sete geradores de trocas adjacentes do estudo S8 original.
- Sementes iniciais 41001 e 81001, somadas a 100 vezes o modo, índice do lote e comprimento. Tempos em nanossegundos por lote. Razões maiores que 1 favorecem o candidato. Q1 e Q3 são a quarta e a décima segunda observações ordenadas, não intervalos de confiança. Não há teste confirmatório pré-registrado.

## Resultados reproduzíveis

[Busca livre](trials.csv) · [Busca limitada](bounded.csv) · [Análise](summarize.py)

```text
trials.csv n mode table reset forward best Q1_best Q3_best wins_best
160 0 8.48 2.63 2.48 2.48 2.34 2.54 15
160 1 2.09 10.37 0.60 0.60 0.59 0.63 0
160 2 1.99 10.66 0.58 0.58 0.57 0.59 0
160 3 2.25 12.92 0.65 0.65 0.64 0.67 0
4096 0 177.92 2.25 49.09 2.25 2.07 2.45 15
4096 1 8.96 10.96 2.34 2.34 2.23 2.49 15
4096 2 2.26 11.23 0.59 0.59 0.58 0.60 0
4096 3 38.87 207.80 10.29 10.29 9.92 10.70 15
262144 0 3309.73 0.88 905.69 0.88 0.78 0.98 3
262144 1 386.34 6.95 101.49 6.95 5.70 8.08 15
262144 2 2.34 11.61 0.60 0.60 0.60 0.61 0
262144 3 445.53 2379.96 116.93 116.93 109.15 120.30 15
bounded.csv n mode table reset forward best Q1_best Q3_best wins_best
160 0 8.31 2.60 2.48 2.48 2.44 2.51 15
160 1 2.13 10.64 0.62 0.62 0.61 0.63 0
160 2 2.04 10.84 0.59 0.59 0.57 0.60 0
160 3 2.28 13.04 0.66 0.66 0.65 0.68 0
4096 0 152.33 1.95 40.87 1.95 1.78 2.10 15
4096 1 4.04 4.95 1.08 1.08 1.06 1.10 14
4096 2 3.62 17.84 0.94 0.94 0.93 0.97 0
4096 3 5.77 31.04 1.58 1.58 1.49 1.62 15
262144 0 2585.45 0.79 723.88 0.79 0.73 1.10 4
262144 1 4.32 0.08 1.12 0.08 0.07 0.09 0
262144 2 3.82 18.89 0.99 0.99 0.97 1.00 3
262144 3 6.70 35.60 1.74 1.74 1.45 1.94 15
```

## Decisão e próxima experiência

Manter a execução direta em blocos para permutações conhecidas. Para sequências longas que podem sincronizar sem reset explícito, testar a busca livre. O limite de 128 aproximou o controle longo da paridade, mas caiu para 1,74× no modo 3 longo e para 0,08× no modo 1 longo. Não adotar um limite universal. Medir um seletor baseado em metadados já disponíveis, sem percorrer a entrada para classificá-la. Comparar também com verificadores especializados de padrões sincronizantes curtos. Validar em rastros reais independentes e incluir o custo da seleção, entrada e saída.

Para 10.000× no sistema, o tempo novo inteiro precisa ser no máximo 0,01% do original. Se 1% permanece intacto, o teto é 100× mesmo com o restante instantâneo. O próximo requisito é medir a fração real de tempo atribuível a essas operações. Nenhuma destas medições estabelece ganho de capacidade cognitiva.

## Reprodução

Lean 4.12.0, C++17 em ARM64 little-endian com NEON e Python 3. Execute em uma cópia de trabalho. Novos tempos variam.

```sh
set -e
lean T50.lean > check-axioms.txt
for src in Suffix Bounded
do
  g++ -O3 -std=c++17 -fconstexpr-ops-limit=100000000 "$src.cpp" -o "$src"
  "./$src" > "$src-new.csv"
done
python3 summarize.py
```

O script analisa os CSV arquivados. Para analisar uma réplica, use uma cópia separada com os novos arquivos nomeados trials.csv e bounded.csv, respectivamente.

## Catálogo dos 50 resultados

### Composição

1. `split` — Executar uma concatenação equivale a passar o resultado do primeiro trecho ao segundo.
2. `chunks` — Três trechos admitem avaliação em etapas sem mudar a ordem.
3. `fuse` — Duas operações consecutivas admitem uma operação composta.
4. `block` — Executar resumos de blocos equivale a percorrer a lista inteira.
5. `replaceWord` — Um trecho de mesma transformação pode substituir outro entre um prefixo e uma operação final.

### Sincronização

6. `syncPost` — Uma transformação constante continua constante sob pós-composição.
7. `syncPre` — Uma transformação constante absorve qualquer transformação anterior.
8. `cut` — Se o sufixo sincroniza, pode-se omitir o prefixo e iniciar o sufixo em qualquer estado.
9. `internalCut` — Um bloco sincronizante interno elimina a dependência do prefixo, preservando o restante.
10. `reset` — Uma atribuição constante permite reiniciar a execução no estado atribuído.

### Execução reversa

11. `backAppend` — Uma varredura reversa admite divisão em duas partes mantendo o acumulador.
12. `reverseRun` — Compor em ordem inversa produz o mesmo resultado da execução direta seguida pelo acumulador inicial.
13. `suffixStop` — Um acumulador constante permite encerrar a varredura reversa.
14. `stopSound` — Qualquer teste de constância sem falsos positivos preserva a resposta mesmo com parada antecipada.
15. `pipeline` — A varredura reversa com parada segura sobre resumos de blocos equivale à execução original.

### Limites das permutações

16. `injComp` — Compor funções injetivas preserva injetividade.
17. `injRun` — Uma sequência de funções injetivas é injetiva.
18. `noSync` — Com dois estados distintos, uma transformação injetiva não sincroniza.
19. `noCut` — Uma sequência injetiva distingue quaisquer duas entradas distintas.
20. `essential` — Uma divergência local sobrevive a qualquer sufixo injetivo.

### Equivalência contextual

21. `after` — Uma equivalência observada por q persiste sob observação posterior.
22. `before` — Uma equivalência observada por q persiste sob prefixo comum.
23. `chain` — Equivalências sob o mesmo observador são transitivas.
24. `erase` — Pode-se remover uma operação que o sufixo não distingue da identidade.
25. `localReplace` — Trechos indistinguíveis pelo sufixo são intercambiáveis naquele contexto.

### Redução local

26. `cancel` — Uma operação seguida de inversa à esquerda se cancela.
27. `absorb` — Uma operação absorvida pela seguinte pode ser omitida.
28. `idem` — Duas aplicações idempotentes reduzem-se a uma.
29. `swap` — Operações que comutam admitem troca adjacente.
30. `braid` — Uma relação de trança comprovada permite substituir triplas para expor reduções.

### Reordenação

31. `move` — Uma operação pode atravessar uma região inteira que comuta com ela.
32. `distant` — Inversas separadas por operações comutativas em relação à primeira se cancelam.
33. `hoist` — Pode-se antecipar uma operação final que comuta com toda a região.
34. `parallel` — Blocos que comutam par a par podem trocar de ordem.
35. `fixed` — Um estado fixo comum permite pular uma região inteira.

### Compressão de estados

36. `simulate` — Uma codificação que respeita cada passo respeita a sequência completa.
37. `quotientState` — Estados com mesma codificação mantêm essa equivalência sob passos compatíveis.
38. `decode` — Um decodificador inverso à esquerda recupera o resultado exato da execução codificada.
39. `observable` — Sincronização no domínio codificado garante a mesma saída observável.
40. `liftSync` — Se a codificação é injetiva, a sincronização codificada implica sincronização concreta.

### Estados alcançáveis

41. `invariant` — Uma propriedade preservada por cada passo é invariante na sequência.
42. `restrictCut` — Basta a constância sobre o conjunto alcançável quando o prefixo termina nele.
43. `guard` — Uma operação neutra no invariante pode ser removida após um prefixo que o preserva.
44. `prune` — Duas continuações equivalentes no conjunto alcançável podem ser trocadas.
45. `witness` — Duas saídas diferentes no conjunto admissível refutam a constância restrita.

### Limites de custo

46. `breakEven` — Para haver ganho, o custo adicional precisa caber estritamente na economia bruta.
47. `target` — Para chegar a 10.000×, o custo adicional isolado não pode exceder um décimo de milésimo do original.
48. `serialBarrier` — Uma parcela incompressível acima desse limite inviabiliza a meta sob o modelo aditivo.
49. `onePass` — Preparação tão cara quanto a execução original impede ganho em uso único.
50. `visits` — Consumir k blocos de quatro reduz em k o número de blocos completos pendentes.

## Literatura e relação com o trabalho

- [Volkov, Synchronization of finite automata](https://journals.rcsi.science/0042-1316/article/view/133711) fundamenta palavras sincronizantes e o problema da perda de dependência do estado inicial.
- [Blelloch, Prefix Sums and Their Applications](https://www.cs.cmu.edu/afs/cs.cmu.edu/project/scandal/public/papers/CMU-CS-90-190.html) fundamenta a composição associativa de resumos. Esta implementação percorre blocos sequencialmente.
- [A Speculative Parallel DFA Membership Test](https://arxiv.org/abs/1210.5093) oferece um precedente de exploração da estrutura de autômatos e SIMD.
- [Computational Representation Theory, Lecture V](https://www.icts.res.in/sites/default/files/GTACM16-2016-11-09-Gerard-5.pdf) contextualiza relações de trança. Aqui a relação é uma hipótese local.
- [Amdahl, 1967](https://www-inst.eecs.berkeley.edu/~n252/paper/Amdahl.pdf) motiva a análise do custo residual. Os últimos lemas usam aritmética inteira aditiva.
