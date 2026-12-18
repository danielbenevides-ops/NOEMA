# Transferência entre arquivos e interferência A–B–A

Execute `python3 -B run.py fit.csv teste.csv` no diretório desta frente. O cabeçalho esperado é `file,i,y,p32,p64,m32,m64`. Cada linha traz a posição, o byte real, dois bytes previstos e as margens. Os arquivos de treino e teste precisam ter nomes disjuntos. O teste requer dois ou mais arquivos. A ordem segue nome e posição crescentes. O script rejeita duplicatas de posição no mesmo arquivo.

## Regra

Quando os módulos discordam, usar como chave os dois bytes previstos e a comparação das margens. A previsão escolhe p64 em empates ou quando falta histórico. Depois da previsão, somar um se p32 acertou ou subtrair um se p64 acertou. Saturar o placar entre −8 e +8. Cada banco armazena até 256 chaves e, quando cheio, descarta a chave atualizada há mais tempo. O limite vale por estado do seletor. Os arquivos CSV, as cópias de controle e os dois modelos preexistentes ficam fora desse limite.

## Leitura dos resultados

Em cada vetor de `hits`, dividir cada valor por `n`. As posições seguem a lista `modes`.

- `p64` sempre usa a segunda previsão.
- `cold` começa vazio a cada arquivo e aprende durante a leitura.
- `frozen` mantém o estado obtido no treino.
- `restart` volta ao estado do treino a cada arquivo e permite atualização.
- `carry` conserva as atualizações entre arquivos do mesmo ensaio.

`novel` percorre os arquivos de teste uma vez. `reverse` repete o ensaio com o estado reinicializado, invertendo a ordem dos arquivos e mantendo a cronologia interna. Medir carry menos restart nas duas ordens. Uma melhora só em uma ordem pode indicar dependência do percurso.

Em outro protocolo, cada arquivo assume uma vez o papel A e seu sucessor cíclico assume B. Cada par começa do estado inicial de seu método. Somente o último arquivo de cada nome de etapa entra na métrica. `A` registra a primeira passagem. `AA` mede a repetição imediata em uma cópia independente. `AB` mede B após A. `ABA` mede o retorno a A após B. Comparar AB contra restart e ABA contra AA. Uma diferença negativa entre ABA e AA indica interferência. O ganho de repetição não conta como novidade. Os percursos compartilham observações e não são amostras independentes.

O tempo de CPU cobre leitura, preparação e todas as estratégias juntas. As predições já vieram prontas. Não há estimativa de aceleração nem atualização dos pesos dos dois módulos. Os nomes distintos não garantem conteúdos inéditos ou independentes em relação às etapas anteriores da NOEMA.

## Controle local

`python3 -B test.py` gera dois arquivos sintéticos de oito posições com previsões idênticas e regras opostas. O método acumulativo passa de 16/16 em AA para 14/16 em ABA e acerta 1/16 em AB. O teste também verifica o limite de 256 chaves, a rejeição de arquivos sobrepostos e a primeira previsão antes do feedback.
