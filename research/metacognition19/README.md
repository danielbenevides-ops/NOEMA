# NOEMA · Monitoramento de decisões

Experimento da issue #19. O controlador estima a chance de sucesso a partir do histórico e reconsidera propostas após falhas. A integração é opcional e não substitui o avaliador. O identificador 0.36 não pôde ser associado a uma revisão específica. O teste de compatibilidade usa a função propose disponível na VM em /opt/noema/work/agents.py.

## Contrato

Uma instância por sessão serial. O chamador fornece um identificador curto e estável do contexto. Use identificadores públicos e evite texto sensível. O controlador guarda em RAM 64 episódios e 128 pares contexto-ação com até 32 resultados cada. A confiança é (1 + acertos)/(2 + observações). O valor 0,5 também representa ausência de dados. O método forget remove episódios e estimativas daquele contexto e invalida a decisão pendente. Não apaga arquivos gravados pelo agente original.

O foco retém três propostas na ordem do agente ou por saliência fornecida a choose. Duas falhas recentes da mesma ação no contexto geram uma penalidade de 0,15 na seleção e podem excluir a proposta se a frequência suavizada for inferior a 0,65. Se todas estiverem sinalizadas, a decisão exige revisão. O escore reportado é a frequência antes da penalidade. Os limiares são hipóteses experimentais.

```python
from awareness.controller import Controller

monitor = Controller()

def cycle(agent, directory, n, context, evaluate, review):
    d = monitor.propose(agent, directory, n, context)
    if d is None:
        return None
    try:
        outcome = review(d) if d.review else evaluate(d)
        monitor.resolve(d, outcome, reviewed=d.review)
    except Exception:
        monitor.resolve(d, None)
        raise
    return d
```

Os dois callbacks são fornecidos por um processo confiável. Devem apenas avaliar candidatos sob os limites do sistema e retornar bool ou None para cancelar. O argumento reviewed registra a decisão do chamador e não autentica o revisor. Não há execução automática de propostas nem alteração de permissões. O agente original mantém seus efeitos de geração e gravação. A ordem das propostas pode não representar qualidade.

## Verificação

A partir desta pasta, com Python 3.12, execute em uma cópia isolada.

```sh
python3 -m unittest discover -s awareness
python3 benchmark.py
python3 smoke.py /opt/noema/work/agents.py
```

O último comando exige código local confiável. Extrai e executa a definição de propose com uma função batch simulada, em diretórios temporários. Não importa o serviço nem chama o modelo. Na Oracle ARM64 e localmente em x86_64 passaram 30 testes. Na VM a sequência foi A, B, B, com confiança 0,5, 0,5 e 0,6667. Isso verifica o contrato da função, não o ciclo de inferência completo.

## Estudo sintético

Em x86_64 com Python 3.12.16, cada semente produz 240 decisões com três contextos alternados, três ações e resultados binários pré-sorteados comuns aos métodos. A melhor ação acerta com probabilidade 0,9 e as demais com 0,2. Na condição de mudança, a melhor ação gira após 120 decisões. Apenas a ação escolhida fornece feedback. A referência de frequência usa a mesma estimativa por contexto e ação, sem revisão. Todos os métodos veem três opções, portanto este ensaio não mede o benefício da seleção de atenção.

Na primeira versão, o bloqueio de opções sinalizadas sem avaliação externa levou a 13,22% de revisões sem resposta no cenário estável e 7,5% de acerto na pior semente. O piloto usou sementes 9301–9330 e contava abstenção como falha. Dados em [pilot.csv](pilot.csv). Após esse piloto, introduzimos a penalidade com limiar e o retorno de avaliação externa. O piloto não é reproduzido pelo script final.

Resultados em [results.csv](results.csv), sementes novas 10301–10330. O simulador fornece um desfecho externo inclusive em revisão. O custo dessa revisão não foi mensurado. O script sobrescreve results.csv.

| Condição | Primeira proposta | Frequência | Controlador | Revisão | Pior semente do controlador |
|---|---:|---:|---:|---:|---:|
| Estável | 43,38% | 86,99% | 87,43% | 0,53% | 81,25% |
| Mudança | 43,43% | 66,94% | 76,42% | 1,24% | 65,42% |

Diferença pareada contra frequência em pontos percentuais, com intervalo t aproximado de 95% calculado por média ± 2,045 vezes o erro padrão das 30 diferenças. Estável +0,44 [−0,34, +1,23]. Mudança +9,47 [+8,28, +10,67], com ganho nas 30 sementes. Brier médio com mudança caiu de 0,1959 para 0,1753, mas as políticas escolhem ações diferentes. Não inferir introspecção desse contraste. O teste é exploratório e não mede ganhos em tarefas reais da NOEMA.

## Limites

Atenção limitada e estimativa de erros são propriedades funcionais. Não testamos difusão global entre módulos independentes, experiência subjetiva ou identidade contínua. A memória desaparece ao terminar o processo. Próximos testes incluem dados reais autorizados, mais de três opções, totais iguais de avaliação, erros de revisão e comparação com detectores de mudança.

Referências para os critérios de avaliação incluem [Butlin et al.](https://arxiv.org/abs/2308.08708) e [Maniscalco e Lau](https://pubmed.ncbi.nlm.nih.gov/22071269/).
