# Escolha dos exemplos para revisão

Executar `python3 -B run.py caminho.csv` com Python 3 e biblioteca padrão. A entrada requer file,i,y,p32,p64,m32,m64. Cada arquivo reinicia o aprendiz. A ordem de saída dos deltas segue a primeira ocorrência do arquivo no CSV. Dentro de cada arquivo as posições i são ordenadas e únicas.

A hipótese é que selecionar desacordos em contextos pouco revistos ou sem vencedor claro ajuda o seletor a superar a consulta gulosa dos primeiros desacordos. O acerto de cada previsão é contabilizado antes de qualquer atualização. O avaliador pontua todos os eventos sem devolver o resultado ao agente. Somente as consultas autorizadas revelam o rótulo ao aprendiz. A simulação conhece o comprimento da sequência para orçar as consultas e supõe retorno imediato após cada decisão. Ambos os especialistas já têm suas predições disponíveis. A igualdade de custos diz respeito ao número de consultas, sem alegação de ganho em tempo ou energia.

A memória local de até 16 contextos separa vencedor por margem, proximidade das margens e presença de espaço em cada palpite. Seleciona p64 por padrão e em empates. Cada resposta rotulada desempata os especialistas que discordaram somando um voto para o vencedor, caso haja um. Concordâncias não fornecem informação discriminante.

Cada política consulta exatamente piso(n/4) rótulos por arquivo.

- stride consulta a cada quatro posições.
- first_diff consulta os primeiros desacordos até o limite. Ocupa vagas restantes no final se necessário. Atinge o máximo possível de desacordos consultados por arquivo, sem consultar o futuro.
- uniform sorteia um subconjunto uniforme de posições sem reposição.
- active estima a demanda de consultas pelo histórico de desacordos. Quando projeta sobra, consulta todos os desacordos. Na escassez, a chance aumenta para contextos com poucas consultas e menor diferença de votos. Completa o orçamento da mesma forma que first_diff.

As contagens p32, p64 e larger_margin são controles sem aprendizado. Para uniform e active, usam-se médias de 16 repetições com semente 480000 + 10000 × repetição + índice de arquivo, ambos a partir de zero. As repetições compartilham o corpus e não são evidência de generalização. Comparar acurácia global e pior diferença por arquivo contra first_diff, inclusive se a consulta ativa perder. Ganhar apenas de uniform não basta. Este é um indicador operacional de seleção ativa, sem inferência sobre experiência subjetiva.

Verificação local em fixture de quatro fluxos de 701 exemplos com proporções de desacordos de 0%, 10%, 50% e 100% e rótulo dado pela margem mais alta. Todos os métodos de revisão gastaram 700 consultas. O controle de margem alcançou 100% por construção. first_diff obteve 99,786% e active 99,757%. Ensaios de prefixos de tamanhos 0–59 verificaram orçamento e máximo de desacordos da política gulosa.
