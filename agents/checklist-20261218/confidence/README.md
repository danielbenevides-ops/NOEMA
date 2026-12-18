# Confiança com retorno tardio

Execute `python3 -B run.py caminho.csv` em Python 3 com as colunas `file,i,y,p32,p64,m32,m64`. O avaliador preserva a ordem do CSV e exige posições crescentes dentro de cada arquivo. Só se deve concatenar arquivos se essa for a ordem desejada do fluxo. O estado passa de um arquivo ao seguinte. Arquivos distintos servem de aproximação para mudanças de domínio. Os nomes não são exportados.

Cada vetor JSON contém tamanho, taxa de acerto original de p64 e quatro erros quadráticos médios de confiança (Brier, menor é melhor). O total pondera cada previsão igualmente. As linhas por arquivo seguem a primeira aparição.

- **half** sempre estima 50%.
- **prior** usa frequência acumulada de acerto, inicializada com um acerto em dois.
- **hist** agrupa margens não negativas de p64 pelo expoente binário limitado a −8…5 e reserva uma classe para zero. Suaviza as frequências de cada grupo com seis observações equivalentes ao prior.
- **adaptive** combina hist com dois estimadores sobre os últimos 192 retornos, um por margem e outro por margem e concordância entre p32 e p64. Ambos usam seis observações equivalentes a hist. A mistura pondera cada estimador por exp(−2 × perda acumulada), com desconto de 0,99 por retorno.

Na previsão de índice t, só chegaram rótulos até t−16. As últimas respostas entram no cálculo da métrica após a última decisão. Não há seleção por resultado no arquivo avaliado. O teste mede a estimação da própria chance de acerto, não muda p64. Brier mede também discriminação. Redução no agregado pode esconder piora em um arquivo. Não prova consciência, detecção de falhas gerais ou transferência independente.

## Controle sintético

`python3 -B run.py --test` usa semente 10904 em três blocos de 512 eventos com mudança de distribuição no central. A alteração dos rótulos a partir do índice 511 deve preservar todas as previsões até o índice 526 inclusive e mudar a seguinte. Localmente o Brier do histograma foi 0,2042433 e o adaptativo 0,1735267. Esse fluxo artificial foi construído para variar e não demonstra ganho no modelo real. O teste separado do leitor CSV com 32 acertos e margem zero passou sem expor o nome do arquivo.
