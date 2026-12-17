# Genesis 035 · Quanto custa avaliar um programa?

**Resultado experimental em x86-64 — 12,86× de aceleração mediana, com 444/448 soluções em ambas as versões.** A mudança foi substituir chamadas recursivas a 12 programas fixos por consultas em tabelas de bytes. A busca, as mutações e a validação final permaneceram iguais. O ganho medido é de tempo de execução. Nenhuma nova capacidade cognitiva foi demonstrada.

[Estudo dos 50 resultados](#50-resultados-matemáticos-para-orientar-o-genesis) · [Código](full.py) · [Medições](full.json) · [Piloto](results.json)

## Método e resultados

A [política do ciclo 034](../cycle034/README.md) gastou 13,61% mais trabalho lógico e perdeu dois acertos no agregado. Neste ciclo escolhemos reduzir o custo de uma operação repetida, mantendo o seletor original. A hipótese é que materializar as funções fixas compensa o tempo de preparação. São 12 × 256 × 256 bytes, ou 768 KiB de valores, mais os contadores. A tabela é reconstruída a cada processo. Mudanças no arquivo de funções exigem nova construção.

**Protocolo.** Base [e5c42a5](https://github.com/danielbenevides-ops/NOEMA/commit/e5c42a52382bf8a6f59e0ab52381aacabd8ee0c0). Compilação C++17 com -O3 e parâmetros de alvo unsigned conforme o 034. Mesma CPU lógica 0, x86_64, g++ (Debian 14.2.0-19) 14.2.0. Piloto com tarefas 5, 6 e 10, sementes 38001–38016, mediana 10,05×. Ampliação para as 14 tarefas conhecidas, sementes 39001–39032, cinco repetições com ordem das versões alternada por tarefa e repetição. O primeiro lançamento ampliado foi abortado pelo verificador ainda configurado para 16 linhas. A medição completa abaixo usa 32 linhas por tarefa desde o início.

Cronômetro monotônico do processo pai desde o lançamento até a coleta da saída, incluindo preparação e verificação, excluindo compilação. Cada versão processou 448 pares tarefa–semente por passagem. Os cinco blocos repetem as mesmas entradas. A razão principal é a mediana das cinco razões dos tempos totais. A faixa observada de 12,58× a 13,05× descreve repetições locais, sem constituir intervalo de confiança para novos computadores.

| Repetição | Original (s) | Tabelas (s) | Razão |
|---|---:|---:|---:|
| 1 | 25.857 | 2.011 | 12.86× |
| 2 | 26.009 | 2.067 | 12.58× |
| 3 | 26.187 | 2.010 | 13.03× |
| 4 | 26.187 | 2.057 | 12.73× |
| 5 | 26.297 | 2.016 | 13.05× |

As colunas seguintes mostram medianas separadas. A mediana das razões pode diferir da razão das medianas.

| Tarefa | Acertos comuns | Original (s) | Tabelas (s) | Razão pareada |
|---|---:|---:|---:|---:|
| 0 | 31/32 | 2.153 | 0.223 | 9.68× |
| 1 | 32/32 | 0.796 | 0.074 | 10.43× |
| 2 | 32/32 | 1.205 | 0.124 | 9.78× |
| 3 | 32/32 | 0.956 | 0.088 | 10.87× |
| 4 | 32/32 | 1.067 | 0.097 | 10.76× |
| 5 | 32/32 | 1.010 | 0.096 | 10.34× |
| 6 | 32/32 | 1.795 | 0.173 | 10.53× |
| 7 | 32/32 | 0.855 | 0.089 | 9.61× |
| 8 | 32/32 | 1.539 | 0.103 | 14.77× |
| 9 | 32/32 | 1.090 | 0.082 | 13.29× |
| 10 | 32/32 | 1.405 | 0.104 | 13.75× |
| 11 | 32/32 | 1.197 | 0.086 | 13.85× |
| 12 | 32/32 | 3.128 | 0.183 | 17.22× |
| 13 | 29/32 | 7.858 | 0.485 | 16.19× |

**Equivalência.** O script confronta a saída completa byte a byte, inclusive genoma, pontuação, validação e trabalho lógico. O JSON guarda o SHA-256 por lote para auditoria. Houve quatro insucessos comuns, um na tarefa 0 e três na 13. Uma solução exige 65.536 acertos na grade inteira. O contador W preserva o custo virtual por construção. A aceleração foi medida por relógio. Não medimos energia, instruções de hardware ou desempenho em ARM. O protótipo não muda o executável padrão.

## Reprodução

A partir de `research/genesis-rsi` em Linux, com Python 3, g++ e afinidade de CPU disponível, execute os dois comandos abaixo. O script usa [o interpretador](../cycle028/trial.cpp) e [a biblioteca](../cycle025/archive.txt), gera variantes temporárias e aborta se houver divergência. Para comparar com os dados registrados, examine os hashes, as contagens e a distribuição de tempos. Uma biblioteca padrão diferente pode mudar o desempate de genomas.

```sh
python3 cycle035/bench.py > piloto-local.json
python3 cycle035/full.py > completo-local.json
```

## O que falta para 10.000×

Se o denominador continuar sendo o tempo original para esta mesma carga, ainda seria preciso um fator de aproximadamente **778×** sobre a versão tabelada. Esse quociente não prevê viabilidade. A lei de Amdahl exige medir o novo perfil antes de extrapolar. Ganhos sobrepostos não se multiplicam. O objetivo científico para serviço contínuo é reduzir segundos totais por solução validada, incluindo falhas, seleção e preparação. Para medir capacidade, separar famílias inéditas e comparar a taxa de soluções com orçamento de CPU igual.

| Ordem | Experimento proposto | Evidência para aceitar |
|---|---|---|
| 1 | Repetir em ARM com lotes de 1, 8, 32 e 128 sementes | Encontrar o ponto de equilíbrio por plataforma. Exigir saída idêntica e ganho no lote de uso real. |
| 2 | Eliminar escritas mortas e avaliar entradas em vetores | Ensaio fatorial com e sem tabela, remoção e vetorização. Rejeitar qualquer diferença semântica. |
| 3 | Distribuir sementes por 1, 2 e 4 núcleos | Medir tempo, segundos de CPU e memória. Separar aumento de vazão de redução de trabalho. |
| 4 | Comparar reinícios e seleção de operadores | Fixar políticas e limites antes do ensaio. Contar fracassos e custo de aprender, exigir melhoria em dados reservados. |
| 5 | Testar generalização | Reservar famílias de programas fora da seleção, por exemplo comparações e controle de fluxo com uma máquina compatível. Relatar separadamente custos de expandir a linguagem. |

**Escopo da pesquisa.** Revisão dirigida de artigos, livros e notas universitárias, orientada por gargalos observados no código. Não é revisão sistemática nem demonstração de 50 melhorias independentes. Os resultados de limite e inferência servem para descartar atalhos enganosos. Apenas as tabelas foram avaliadas experimentalmente nesta rodada.

## 50 resultados matemáticos para orientar o Genesis

Os itens 1–5 são proposições demonstradas aqui para esta máquina, sem reivindicação de originalidade. Os demais incluem teoremas clássicos, desigualdades e corolários identificados. A aplicação sugerida depois de cada enunciado é uma hipótese de engenharia, salvo o teste das tabelas. As referências junto a cada grupo indicam a base matemática. ln denota logaritmo natural.

### A. Equivalência exata e custo do interpretador

Base [aritmética modular](https://www.cs.columbia.edu/~gtchuang/discrete/lectures/Lecture22.pdf), [fluxo de dados](https://www.cs.cornell.edu/courses/cs4120/2023sp/notes.html?id=mop) e código de `cycle028/trial.cpp` com alvos sem sinal do 034.

1. **Projeção em oito bits.** Para cada operação primitiva f, π(f(a,b)) = π(f(π(a),π(b))), com π(x) = x mod 256. Soma, diferença e produto preservam congruências porque 256 divide 2³². Cópia, XOR e AND atuam bit a bit. Por indução, a propriedade vale após cada instrução. Uma divisão ou deslocamento à direita nos programas exigiria nova prova. O seletor de posições é separado e permanece intacto.
2. **Extensão à biblioteca acíclica.** Se a entrada j chama apenas índices menores, a tabela das 65.536 combinações de bytes produz a mesma resposta para quaisquer dois argumentos sem sinal. Prova por indução em j, substituindo cada chamada anterior pela igualdade do item 1. A verificação de aridade no código impede ciclos. Este é o fundamento do teste 035.
3. **Custo lógico constante por programa.** Sem desvios dependentes dos dados, C(g) = 8 + Σ C(f) sobre as chamadas diretas, contando repetições. Basta somar os nós da árvore de execução. Logo uma consulta pode creditar C(f) ao contador histórico sem efetuar a recursão. Esse contador deixa de representar instruções físicas.
4. **Eliminação de escrita morta.** Se o destino não pertence ao conjunto de registradores necessários ao sufixo, remover a instrução pura preserva a saída. Prova por indução reversa a partir de {r0}. Para escrita necessária, retire o destino e inclua os operandos lidos, inclusive o valor anterior se for usado. Aplicar só ao plano de execução, preservando o genoma e o contador lógico.
5. **Limiar de amortização.** Com custo de preparação B e custos constantes d e q por chamada direta e tabelada, B+nq < nd se e somente se d>q e n>B/(d−q), para B≥0. Para funções heterogêneas somar nⱼ(dⱼ−qⱼ). Medir lotes pequenos antes de ativar a tabela em um serviço que recebe uma semente por processo.

### B. Limites de velocidade

Fontes [Cornell](https://cvw.cac.cornell.edu/parallel/efficiency/amdahls-law), [trabalho e caminho crítico](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/CSE613-lecture-4.pdf), [Blumofe e Leiserson](https://sites.cs.ucsb.edu/~cappello/190B/papers/CilkJACMp720-blumofe.pdf).

6. **Lei de Amdahl.** Acelerar uma fração p por k dá S=1/(1−p+p/k), com carga fixa, sem custos extras. Para atingir 10.000× com k finito, a fração restante precisa ficar abaixo de 0,01%. Medir novamente após cada mudança.
7. **Limite de trabalho.** P processadores executando uma unidade por passo precisam de Tₚ≥W/P para W unidades. Comparar segundos de CPU e tempo decorrido separadamente para não atribuir mais hardware ao algoritmo.
8. **Limite de dependências.** Tₚ≥D para caminho crítico de comprimento D, pois seus nós não se sobrepõem. Medir a sequência de seleção entre gerações antes de paralelizar avaliações.
9. **Brent, escalonamento guloso.** Em grafo acíclico de operações unitárias, Tₚ≤W/P+(1−1/P)D. Passos incompletos reduzem a profundidade restante. Estimar o ganho ideal de distribuir sementes, conferindo depois memória e sincronização.
10. **Roubo de trabalho.** Para computação plenamente estrita no modelo aleatório de Blumofe e Leiserson, E[Tₚ]≤T₁/P+O(D). Usar fila dinâmica para sementes com durações desiguais. A garantia não inclui disputa pela memória ou comunicação remota arbitrária.

### C. Tempo até uma solução

Fontes [Lengler](https://arxiv.org/abs/1712.00964), [capítulo sobre deriva](https://cs.adelaide.edu.au/~frank/papers/TheoryBook2019-selfarchived.pdf) e [Doerr, Johannsen e Winzen](https://arxiv.org/abs/1101.0776). Considere potencial X não negativo de estados finitos, 0 absorvente, menor nível positivo m, início x>0 e tempo de chegada T. Exigir limites condicionais válidos antes da chegada, inclusive dado o histórico.

11. **Deriva aditiva superior para o tempo.** Se E[Xₜ−Xₜ₊₁ | histórico]≥δ>0, então E[T]≤x/δ. Procurar uma medida estável de erros em exemplos reservados para desenvolvimento. A pontuação que alterna pesos não é automaticamente esse potencial.
12. **Deriva aditiva inferior para o tempo.** Se a queda esperada é no máximo Δ>0 e E[T] é finita, E[T]≥x/Δ. Somar as quedas até a absorção demonstra o limite. Identificar fases com teto baixo de progresso.
13. **Deriva multiplicativa.** Se a queda esperada é pelo menos δXₜ, E[T]≤(1+ln(x/m))/δ. Testar se a melhoria proporcional se sustenta perto de zero. Uma média global não basta.
14. **Deriva variável.** Com queda esperada ≥h(Xₜ) para h positiva não decrescente, E[T]≤m/h(m)+∫ₘˣ du/h(u). Estratificar os dados por erro para localizar a faixa cara. Validar a monotonicidade antes de integrar.
15. **Níveis de aptidão.** Sem retornar a níveis piores e com probabilidade condicional de saída ≥pᵢ>0 em cada nível não final, E[T]≤Σ1/pᵢ. Cada espera é dominada por uma geométrica. Registrar o melhor resultado histórico sob critério fixo.

### D. Reinícios e caudas longas

Fonte [Luby, Sinclair e Zuckerman](https://www.cs.utexas.edu/~diz/pubs/speedup.pdf). Nos itens 16–19 use tentativas independentes, mesma distribuição de tempo T até solução validada, corte c e p=P(T≤c)>0. Corolários por renovação e independência.

16. **Tempo com corte fixo.** E[R]=E[min(T,c)]/p. Condicionar à primeira tentativa dá E[R]=E[min(T,c)]+(1−p)E[R]. Comparar cortes de 24, 48, 96 e 192 gerações em unidades de tempo reais.
17. **Custo de reinicializar.** Se apenas falhas exigem despesa adicional b, E[R]=(E[min(T,c)]+b(1−p))/p. Somar o custo médio geométrico das falhas. Contabilizar recompilação ou reconstrução de tabelas só quando de fato ocorrerem.
18. **Amplificação independente.** Após k tentativas a falha conjunta é (1−p)ᵏ. Para 0<p<1 e risco α, bastam ⌈ln α/ln(1−p)⌉ tentativas. Reutilizar estados correlacionados invalida o produto.
19. **Corrida paralela.** Para k réplicas independentes, P(min Tᵢ>t)=P(T>t)ᵏ. Para tempos inteiros não negativos, somar essa expressão sobre t≥0 dá a média do mínimo. Testar latência com cancelamento e medir também CPU desperdiçada.
20. **Reinício universal de Luby.** Para algoritmo Las Vegas de duração inteira desconhecida, a sequência 1,1,2,1,1,2,4,… alcança custo esperado O(ℓ(1+ln ℓ)) para ótimo de reinícios ℓ. Exigir verificação exata e chance positiva de resolver. Não transferir o limite a populações que compartilham memória.

### E. Biblioteca de soluções e testes

Fontes [otimização submodular](https://homes.cs.washington.edu/~marcotcr/blog/greedy-submodular/), [cobertura](https://arxiv.org/abs/2411.05553) e [Mirzasoleiman et al.](https://arxiv.org/abs/1409.7938). Seja F(S) o peso não negativo de casos cobertos por ao menos um membro de S, em matriz congelada. F(∅)=0.

21. **Submodularidade da cobertura.** Para A⊆B o ganho de adicionar e a A é pelo menos o ganho em B, pois sobram menos casos descobertos em B. Construir uma matriz de mutantes detectados por caso. Sinergia entre bibliotecas pode quebrar essa propriedade para a velocidade.
22. **Nemhauser, Wolsey e Fisher.** Sob limite de k itens e função monótona submodular normalizada, o guloso alcança ≥1−(1−1/k)ᵏ≥1−1/e do ótimo. Cada passo cobre ao menos 1/k da lacuna. Selecionar uma bateria curta de testes preliminares.
23. **Guloso preguiçoso de Minoux.** Pela diminuição marginal, ganhos antigos são limites superiores. Reavaliar o líder até superar os demais limites certifica a escolha gulosa exata com desempate consistente. Medir quantas avaliações foram poupadas.
24. **Guloso estocástico.** Para n elementos e limite k, amostrar aproximadamente (n/k)ln(1/ε) itens disponíveis por passo, até o total restante, dá fator esperado 1−1/e−ε com O(n ln(1/ε)) avaliações no regime usual de ε pequeno. Útil em arquivos grandes, provavelmente excessivo para 12 itens.
25. **Cobertura gulosa com custos.** Para universo de m casos cobráveis, custos positivos fixos e conjuntos que juntos cobrem tudo, minimizar custo por novo caso custa no máximo Hₘ vezes o ótimo, Hₘ=Σᵢ₌₁ᵐ 1/i. Com r casos restantes, cobrar no máximo OPT/r por caso prova o limite. Usar para triagem, mantendo a verificação exaustiva.

### F. Seleção de operadores com orçamento limitado

Fonte [Lattimore e Szepesvári, Bandit Algorithms](https://tor-lattimore.com/downloads/book/book.pdf), capítulos sobre UCB, MOSS, EXP3 e limites inferiores. K braços, horizonte n≥K, arrependimento medido em recompensa perdida frente ao melhor braço fixo. Para testes independentes por tarefa, congelar recompensa em [0,1], por exemplo sucesso vezes max(0,1−tempo/orçamento). Auditar acertos à parte.

26. **UCB estocástico.** Para recompensas independentes e estacionárias por braço com lacunas Δᵢ>0, UCB com bônus apropriado tem arrependimento esperado O(Σ ln(n)/Δᵢ). Alocar mais sementes aos operadores promissores. Não atualizar a própria biblioteca durante o teste.
27. **MOSS.** No modelo estocástico limitado, esse índice com horizonte conhecido alcança O(√(Kn)) no pior caso. Comparar com UCB quando várias alternativas parecem empatadas e o número de ensaios é fixo.
28. **EXP3.** Com sequência adversarial fixada antes do sorteio, perdas em [0,1] e taxa adequada, o arrependimento esperado é O(√(Kn ln K)). Testar em currículo variável. O comparador é um braço fixo, não um oráculo por tarefa.
29. **Limite minimax.** Para K≥2 há instâncias estocásticas limitadas com arrependimento esperado Ω(√(Kn)) para qualquer política. Restringir a quantidade de operadores por torneio quando o orçamento é pequeno.
30. **Lai–Robbins, caso Bernoulli.** Para política uniformemente eficiente e médias interiores, lim inf E[Nᵢ(n)]/ln n ≥1/kl(μᵢ,μ*) para braço inferior. Nᵢ é o número de usos e kl a divergência binária. Sucessos quase empatados exigem exploração. Não aplicar essa fórmula diretamente ao tempo contínuo.

### G. Incerteza dos experimentos

Fontes [notas de Berkeley](https://people.eecs.berkeley.edu/~bartlett/courses/281b-sp08/13.pdf) e [Stanford](https://cs229.stanford.edu/notes_archive/cs229-notes-all/hoeffding.pdf). Usar a semente como unidade pareada dentro de uma tarefa. Repetir o mesmo programa mede ruído de execução, sem gerar novas amostras independentes de busca.

31. **Markov.** Para T≥0, P(T≥t)≤E[T]/t, t>0. Um corte de quatro vezes uma média populacional conhecida limita a cauda a 25%. Uma média ajustada no mesmo lote não assegura esse valor.
32. **Chebyshev.** Para variância finita, P(|X−μ|≥a)≤σ²/a². Com n pares independentes de mesma distribuição a variância da média das diferenças cai a σ²/n. Inspecionar heterogeneidade antes de agregar tarefas.
33. **Hoeffding.** Para n observações independentes em [0,1], desvio absoluto da média ≥ε tem probabilidade ≤2 exp(−2nε²). Para ±0,05 com risco 0,05 bastam 738 observações sob essas hipóteses. Diferenças em [−1,1] exigem reescalonamento.
34. **McDiarmid.** Se alterar apenas a entrada independente i muda f em no máximo cᵢ, P(f−Ef≥t)≤exp(−2t²/Σcᵢ²). Limitar a contribuição de cada tarefa antes da análise. O quociente de tempos sem piso no denominador pode não satisfazer limites úteis.
35. **Boole e Bonferroni.** P(∪Eᵢ)≤ΣP(Eᵢ), sem independência. Para 50 testes confirmatórios pré-fixados, risco individual 0,001 controla o risco familiar em 0,05. A lista de resultados matemáticos não representa 50 testes executados.

### H. Decidir quando parar

Fontes [Ville](https://stat.cmu.edu/~aramdas/martingales18/L13-Ville%27s.pdf), [martingais](https://www2.stat.duke.edu/courses/Fall11/sta205/lec/topics/mg.pdf), [teste sequencial](https://courses.cs.washington.edu/courses/cse541/25sp/resources/lecture_16.pdf) e [Howard et al.](https://arxiv.org/abs/1810.08240). Para informação disponível até t, uma supermartingala tem esperança condicional do próximo valor no máximo igual ao atual.

36. **Parada opcional limitada.** Para supermartingala integrável e tempo de parada limitado τ, E[Mτ]≤E[M₀]. Definir teto de avaliações. Isso não garante ausência de viés para qualquer estimativa escolhida após observar dados.
37. **Martingala da razão de verossimilhanças.** Entre dois modelos simples com dominância adequada, o produto das razões condicionais alternativa/nula tem média condicional preservada sob a nula, pois cada fator integra a 1. Comparar taxas Bernoulli pré-especificadas quando sementes forem independentes.
38. **Desigualdade de Ville.** Para supermartingala não negativa iniciada em 1, P(sup Mₜ≥1/α)≤α. Interromper uma comparação quando a evidência válida ultrapassar 20 para α=0,05, ajustando a multiplicidade entre propostas.
39. **Sequência de confiança por distribuição do risco.** Corolário de 33 e 35. Em t usar αₜ=α/[t(t+1)] e raio √(ln(2/αₜ)/(2t)) para média i.i.d. em [0,1]. Como Σαₜ=α, todos os intervalos cobrem simultaneamente com probabilidade ≥1−α. Simples de auditar, mas conservador.
40. **Sequências com taxa do logaritmo iterado.** Para incrementos condicionalmente subgaussianos com escala uniforme conhecida, fronteiras por blocos geométricos dão raio O(√((ln ln t+ln(1/α))/t)) para t grande. Implementar a fronteira completa de Howard et al. com constantes explícitas antes de decidir. A ordem assintótica sozinha não é um teste.

### I. Quanto o histórico realmente informa

Fonte [MIT 6.441, Polyanskiy e Wu](https://ocw.mit.edu/courses/6-441-information-theory-spring-2016/pages/lecture-notes/). Distribuições discretas, logaritmos naturais. Seja Y o operador de menor custo validado, X o histórico e Z seu resumo. Definir os rótulos com repetições independentes para reduzir ruído.

41. **Desigualdade de Gibbs.** D(P∥Q)≥0, com igualdade apenas para distribuições iguais. A perda logarítmica esperada de prever Q é H(P)+D(P∥Q). Comparar previsões com a frequência histórica em tarefas reservadas.
42. **Regra da cadeia da informação mútua.** I(Y;X,Z)=I(Y;X)+I(Y;Z|X). Quantificar o valor adicional da diversidade após observar estagnação. Estimativas empíricas podem superestimar informação em amostra pequena.
43. **Processamento de dados.** Se Y→X→Z é cadeia de Markov, I(Y;Z)≤I(Y;X). Um resumo determinístico pode baratear a previsão, mas não cria informação sobre o vencedor. Comparar memória resumida e completa.
44. **Fano.** Para K≥2 rótulos e estimativa de Y a partir de X com erro p, H(Y|X)≤h(p)+p ln(K−1), com h entropia binária. Entropia residual alta limita a identificação. Distinguir erro de classificação de custo de escolher um quase empate.
45. **Pinsker.** TV(P,Q)≤√(D(P∥Q)/2). Para recompensa fixa em [0,1], a diferença de expectativas não supera TV. Usar como análise de sensibilidade entre distribuições conhecidas. Estimar divergência entre famílias desconhecidas exige dados adicionais.

### J. Generalização e controle da autocorreção

Fonte [Shalev-Shwartz e Ben-David, Understanding Machine Learning](https://www.cambridge.org/core/books/understanding-machine-learning/3059695661405D25673058E43C8BE2A6), capítulos 2, 4–6 e 26. H é uma classe fixada antes dos dados de avaliação. Perda limitada e exemplos i.i.d. da distribuição pretendida, salvo indicação contrária.

46. **PAC realizável finito.** Em classificação sem ruído com hipótese perfeita em H, a chance de alguma hipótese consistente ter erro >ε é ≤|H|exp(−nε). Fixar candidatos antes do teste. Uma nova mutação escolhida usando os erros do teste quebra essa justificativa.
47. **Convergência uniforme finita.** Para perdas em [0,1], com confiança 1−δ, o maior desvio entre risco e média empírica é ≤√(ln(2|H|/δ)/(2n)). Aplicar a torneios fechados com a mesma bateria para todos.
48. **Excesso de risco do minimizador empírico.** Se o desvio uniforme é ≤ε, o minimizador empírico fica a até 2ε do melhor risco na classe. Aplicar o limite primeiro ao escolhido e depois ao ótimo prova o resultado. Escolher por custo com penalidade pré-fixada para falha.
49. **Sauer–Shelah.** Uma classe binária de dimensão VC d realiza no máximo Σᵢ₌₀ᵈ binom(n,i) padrões em n pontos. Para n≥d≥1 isso é ≤(en/d)ᵈ. Limitar a complexidade do seletor antes de ampliar os sinais de entrada.
50. **No Free Lunch para classificação.** Sem restrições sobre os rótulos em domínio suficientemente grande, para todo aprendiz há distribuição realizável pela classe de todas as rotulações em que poucos exemplos deixam erro relevante. Sob rótulos aleatórios independentes o erro esperado em ponto nunca visto é 1/2. Exigir transferência entre famílias, além de novas sementes da mesma fórmula.
