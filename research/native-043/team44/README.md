# NOEMA Native 0.43 — equipe 44, experimento isolado

Hipótese da issue #23. Aprender quando consultar o sufixo mais longo em vez da fusão de dois preditores nativos deve melhorar a precisão entre ciclos e reduzir custo total frente à melhor opção fixa. **Não promover.** A retenção ajudou frente ao reinício. A regra fixa venceu nas duas confirmações. Não há evidência de crescimento exponencial.

## Aprendizado contínuo e metacognição

Os classificadores nativos ARM64 scale39 e scale40 predizem o próximo byte usando contextos de 32 e 64 bytes. A fusão congelada de lab41 foi ajustada em uma etapa anterior (épocas 4/2) e aplicada a checkpoints da época 8/8. Nenhum modelo externo. Na variante compacta, a tabela local de sufixos (2, 3, 5, 8 e 13 bytes) é reconstruída em cada arquivo. Um segundo estado guarda só os ganhos relativos por comprimento, confiança e suporte. O voto usa o rótulo somente depois da escolha. Não se alteram os pesos neurais.

Três famílias geradas (grade numérica, delimitadores aninhados e eventos), quatro ciclos de 480 posições cada. Cada arquivo tem 704 bytes, posições 64 a 700 a cada quatro bytes. Sementes 884400–884403 no piloto, 884500–884503 na réplica, emparelhadas entre famílias. O estresse alterna as três gramáticas em duas fronteiras irregulares por arquivo (shift44.py, sementes 561000–561011 para fronteiras). É uma nova composição das famílias originais.

| Método | Piloto / 1920 | Réplica / 7680 | Mudanças internas / 7680 |
|---|---:|---:|---:|
| online42 | 1050 | — | — |
| Sufixo completo | 1280 | — | — |
| adapt43 | 1211 | — | — |
| Reinício por arquivo (cold) | 1265 | 4848 | 4080 |
| Reinício por ciclo (reset) | — | 4964 | 4284 |
| Memória entre ciclos (warm) | 1314 | 5026 | 4374 |
| Sufixo compacto fixo (fixed) | — | 5068 | 4408 |

As quatro rotações de cada confirmação reutilizam as mesmas 1.920 posições. Não são amostras independentes. A comparação que isola retenção entre ciclos é warm contra reset. Na réplica, 59 dos 62 acertos adicionais vieram da grade numérica. Por etapa, warm somou 1241, 1260, 1262 e 1263. No estresse, 1071, 1099, 1102 e 1102. Há saturação. Pior queda na réplica contra fixed de 9 em 480.

Preparação comum incluindo geração, compilação e inferência em tempo de parede de 6,058 s, 5,666 s e 5,607 s. Somando à preparação a média de seleção e avaliação por rotação, réplica warm 5,774 s e fixed 5,778 s, estresse warm 5,718 s e fixed 5,714 s. CPU de seleção e avaliação nas quatro rotações da réplica 428,574 contra 416,647 ms, no estresse 442,066 contra 426,920 ms. Não há redução consistente. Tempos excluem inicialização do interpretador, importações e gravação final de relatórios. O controle fixo compartilha inferência embora não precise de todos os módulos. O piloto reconstrói bancos de ajuste para os controles completos por ciclo. Não inferir ganho de produção dessas diferenças.

## Memória, auditoria e reversão

- ledger44 mantém episódios de métricas, resumos agrupados e histórico de mudanças de ramo em SQLite. ingest44 reabriu e conferiu 20 episódios. Três testes cobrem falhas e reversão. É um registro de experimentos, não uma identidade autobiográfica.
- restart44 abriu cinco processos. Após reverter e repetir o último ciclo, os 337 acertos e contadores finais foram idênticos. Avalia o seletor, não reinicia os serviços de treinamento.
- reference44 confirmou os três totais do piloto pela implementação adapt43. prefix44 inverteu os bytes futuros e o alvo até o compromisso com a previsão. Nenhuma das 7.680 escolhas mudou com os CSV de inferência fixos. Não audita a inferência C. A auditoria do piloto não achou sobreposição exata de contextos completos com o treino.
- O conjunto anterior lab43/new já foi visto. Réplica de referência com 3642 posições, adapt43 2215, online42 2174 e sufixo 2164. Não integra as amostras novas.

## Falhas, integração e representação funcional

As sondas testam acesso a chaves curtas e longas da memória. probe44 cobre apenas blocos completos do conjunto visto. probe_new44 usa os novos fluxos. Uma janela de 1024 bytes cobre todo o arquivo e torna a recuperação artificialmente simples. Com 128 bytes, o reparo elevou 722 para 1035 acertos na pane total (média embaralhada 823,04 em 199 permutações), mas reduziu 1056 para 1035 na pane parcial. Acionar o mesmo mecanismo em memória saudável custou 39 acertos.

Em selective44, 21 de 24 blocos com falhas por chave foram detectados. Houve 5 alarmes falsos em 36 blocos sem falha, todos em remoções benignas. Acertos com reparo 1021, sem reparo 992, controle embaralhado esperado 980,6 e saudável 1074. A sonda é programada. Não demonstra consciência, experiência subjetiva ou autodiagnóstico aprendido.

## Síntese, curiosidade e arquitetura

- reuse44 separa por arquivo treino (0/2/4) e validações rotativas (1/3/5). O prior histórico podia ver rótulos de validação novamente. O controle corrigido usa 8 sementes pareadas, 3 snapshots e 64 árvores por etapa. Reuso 42899 contra busca fria 42903 em 90816 avaliações repetidas. CPU 1351,31 contra 1342,68 ms. Transferência repetida entre snapshots não comprova generalização.
- world44 avalia 1275 hipóteses simbólicas, 64 mundos por família, quatro intervenções e 11 respostas cegas por mundo. Curiosidade contra seleção aleatória variou de −0,28 a +3,41 pontos, sem ganho conclusivo. CPU de 452 contra 121 ms, mais 41 ms comuns. O subobjetivo é informativo, o objetivo final é fornecido.
- kernel44 confirmou 42496 casos de equivalência float32. O divisor 166 de scale39 para soma de pesos 168 foi preservado. Não corrigir checkpoints em uso. Índices de 16 bits reduziriam as duas matrizes de 14,86 para 7,43 GB mais tabelas. speed44 mediu penalidade de CPU de 43,7% a 57,4% em leitura sintética. Não houve mudança no treino.

## Próximo teste proposto

Congelar critérios antes de novas sementes. Medir custo completo com e sem inferência desnecessária no controle fixo. Reservar famílias inteiras fora do desenvolvimento. Comparar reparo condicional com nunca reparar e sempre reparar sob remoções benignas e falhas seletivas de 20%, 50% e 80%. Exigir vantagem de precisão e custo frente à melhor referência antes de propor integração. Ver [reprodução](RUN.md).
