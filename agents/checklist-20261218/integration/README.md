# Comunicação e autoavaliação funcional

Hipótese exploratória. A mensagem atual do módulo de 32 bytes ajuda o seletor a prever se o módulo de 64 bytes acertará e a escolher o próximo byte. Para apoiar os dois efeitos, exigir simultaneamente mais acertos e Brier menor com o canal ativo do que em cada controle, incluindo o canal desligado. Comparar ainda os acertos com a escolha fixa de 64 bytes. Examinar a pior regressão por arquivo antes de propor uso.

Usar Python 3 sem dependências. Executar `python3 -B run.py caminho.csv` sobre previsões congeladas do laboratório 41 com campos file,i,y,p32,p64,m32,m64. Ordenar por posição e reiniciar em cada arquivo. As margens são valores numéricos finitos. O CSV precisa ter ao menos 32 observações por arquivo.

A primeira metade de cada arquivo ajusta dois estimadores de acerto, um por candidato. O estimador local agrupa pela margem do módulo 64 acima da mediana inferior, com suavização de Laplace. Se a mediana coincidir com o máximo, usar o maior valor estritamente menor disponível como limiar. O canal transmite o byte e o nível binário de margem do módulo 32. A tabela conjunta acrescenta a concordância com o byte local e o nível da margem remota. Cada célula recebe oito pseudo-observações na proporção local. Congelar as tabelas e pontuar a metade restante em blocos completos de 16. Descartar qualquer cauda incompleta. Empates favorecem 64.

| Campo | Mensagem disponível para selecionar |
|---|---|
| live | pacote atual de 32 bytes de contexto |
| off | apenas tabela local |
| lag16 | pacote da mesma posição relativa do bloco anterior |
| lag16_perm_mean | média de 24 permutações do bloco anterior com sementes de 0 a 23 |

A ablação mantém os dois candidatos atuais disponíveis ao executor. O seletor indica qual candidato executar sem precisar ver o byte remoto. Nos controles temporais, a concordância compara o pacote atrasado com o byte local atual. A permutação usa exclusivamente o passado e mede o efeito adicional de perder o alinhamento sob atraso. Não há permutação simultânea que antecipe mensagens futuras.

hits conta acertos da resposta selecionada. route32 conta escolhas de 32. brier64 é a média do erro quadrático na probabilidade de acerto do módulo 64, sempre com o mesmo alvo em todos os braços. fixed64 conta acertos de 64. worst_live_off_pp é a pior diferença de acurácia em pontos entre canal ativo e desligado por arquivo. Os braços compartilham os exemplos, as 24 permutações não são 24 conjuntos independentes. O efeito medido é uma intervenção sobre o seletor em reprodução com entradas fixas. Não demonstra causalidade sobre os pesos, integração global da arquitetura, consciência subjetiva nem aceleração. O protocolo usa rótulos locais de calibração e requer nova avaliação para generalização sem ajuste.

Verificação local com `python3 -B test_fixture.py`. A margem remota foi construída para revelar a resposta binária. Com semente 502, o seletor ativo obteve 1024 de 1024, o desligado 514 e o atrasado 493. Inverter todos os rótulos de avaliação preservou o total de escolhas em cada braço. Este teste valida o instrumento, não mede a capacidade da NOEMA.
