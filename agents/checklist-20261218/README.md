# NOEMA Native · checklist experimental de 18/12/2026

Trabalho da frente #6 em paralelo com os demais laboratórios. Execução isolada em Oracle ARM64. Pesos de Scale39/40 congelados. Nenhum motor de IA externo. Os scripts são experimentos em Python com inferência nativa e usam somente a biblioteca padrão. Nada instalado em produção. A numeração dos diretórios anteriores identifica dependências, sem presumir uma versão oficial nova.

## Como repetir

Criar uma cópia descartável desta pasta diretamente sob /var/tmp/noema33, entrar nela e executar `nice -n 18 bash reproduce.sh`. Necessita dos artefatos privados da VM, Python 3.14, bibliotecas .so compatíveis, checkpoints best e Lean 4.12. Não colocar os CSV de inferência nem pesos no GitHub. Os testes de fixture e cycles.py podem rodar localmente sem esses dados. Os resultados em results/ são agregados. Comparar contagens, pois os tempos dependem da carga. No experimento original, a suíte foi rodada em duas etapas e os controles sintéticos rodaram localmente. O comando reúne essas etapas.

- transfer tem 3.784 posições nos cinco arquivos da rodada j4CopB, já examinados. fit.csv para ajuste e validação vem da mesma rodada, com arquivos distintos.
- fresh tem 5.120 posições em funções Python, JSON, CSV, contas e caracteres aleatórios. blind tem 5.120 posições em condicionais Python, XML, logs, SQL e letras aleatórias. Dois fluxos por formato. O nome blind identifica o lote, não uma garantia de teste cego. Ambos foram vistos antes da versão com orçamento.
- finalset tem 5.090 posições nos seis run.py desta própria equipe. Arquivos criados após o treinamento. As saídas já foram examinadas antes do último ajuste de orçamento. Não são seis amostras independentes de uma população de programas.
- As previsões são do próximo byte a cada quatro posições após 64 bytes. A memória recebe o prefixo completo, inclusive os bytes intermediários. Os testes de seleção nos CSV recebem apenas as linhas amostradas. As intervenções são comparáveis dentro de cada protocolo. Ciclos, posições e máscaras repetidas não são novas amostras independentes.

## Decisões da checklist

1. Aprendizado do zero restrito. Continuidade testada para contagens aprendidas e regras manuais. Nenhum novo pré-treinamento.
2. Memória e retomada. cycles.py armazena até 4.096 contextos ordenados, faz escrita com substituição atômica e testa SHA-256. Em 160 recuperações, estado serializado idêntico. Em 120 truncamentos o último estado válido mais repetição do lote reconstruiu a versão original. Falhas simuladas em diretório temporário, sem teste de queda de energia ou corrupção dos pesos reais.
3. Transferência. Em finalset, carry 2382 vs restart 2383. Em transfer, 1809 vs 1803. Não concluir vantagem sistemática. Repetir A em A-B-A mede interferência, não novidade.
4. Confiança com feedback 16 posições depois. Brier adaptativo vs histograma em fresh 0,06611 vs 0,07562 e em blind 0,11183 vs 0,13090. Pior em transfer 0,18166 vs 0,18133 e finalset 0,18370 vs 0,18302. Menor é melhor.
5. Falha silenciosa. No histórico, substituir saídas por previsões antigas em blocos reduz a acurácia do principal para 30,49%. A detecção por desempenho recupera 43,36%, abaixo dos 45,59% do reserva permanente. Falha simultânea não recuperada. Atraso e taxa de falsos alarmes constam nos JSON. O deslocamento circular é placebo retrospectivo. v2 falha em fluxos periódicos.
6. Curiosidade. Com 25% dos rótulos arredondados por arquivo, consulta ativa perde por margem pequena para consultar primeiro os desacordos em todos os quatro conjuntos. Custos de inferência dos dois canais não entram nessa comparação.
7. Síntese. 105 expressões. A vencedora no ajuste perdeu três acertos contra a melhor referência de validação. A regra de promoção a rejeitou antes de avaliar os quatro conjuntos. Os ensaios usam a mesma decisão de seleção.
8. Automelhoria cumulativa em aberto. cycles.py mede quatro lotes sucessivos de 2.112 bytes, oito sementes e cinco formatos. Mesmo teste congelado, sem atualização por rótulos do teste. Primeira e quarta rodadas acumuladas 72,65% e 73,06%. Controle frio na quarta 73,00%. Mudando de domínio, 1,92% vs 1,96%. Sem evidência robusta de progresso sustentado. O teste de mudança é severo, sem fallback para o modelo. Cada linha de cycles.json contém semente, formato, ciclo, acertos frio e frio deslocado, acumulado e acumulado deslocado, tamanho do banco, ms CPU frio, acumulado e diagnóstico de persistência. O diagnóstico inclui recuperação e reexecução. A comparação por lote não iguala o custo histórico total.
9. Integração funcional. Canal ativo vs desligado em finalset, 1209 vs 1208 acertos em 2496, Brier 0,191565 vs 0,194010. Em fresh, empate nos acertos e ambos abaixo de p64. Isso não identifica experiência subjetiva.
10. Inteligência geral e consciência subjetiva sem demonstração. Os métodos selecionam comportamentos em tarefas delimitadas.

## Teste de inferência com custo real

plastic.py e blend.py exploram previsões pré-computadas. Em live.py cada fallback invoca Scale40 e verifica a previsão registrada. Não usar tempos de replay como aceleração. A regra online42 é a lógica de consulta original com banco vazio por arquivo e fallback p64, sem pré-carga de fit nem fusão. Portanto não é o mesmo sistema completo da madrugada. A política fold agrupa dígitos sob o símbolo # e usa sufixos 1,2,3,5,8,13. Essa abstração foi fornecida manualmente e colide com # literal. Na exploração inicial fold priorizava o fallback em ausência de sufixo bruto. No ensaio ao vivo, usa somente a tabela normalizada antes de recorrer ao modelo.

A política budget começa com a regra antiga, acumula o saldo de acertos relativos saturado em ±40 e muda acima de três. Enquanto usa a forma normalizada, evita inferência só para comparação, salvo auditoria a cada 16 posições ou quando precisa de fallback. Atualiza quando dispõe das duas respostas. Há viés de observação possível. Estado reiniciado por arquivo. Sem acesso ao identificador do formato na escolha.

| Conjunto | online42 | fold | budget | Segundos online42 / fold / budget |
|---|---:|---:|---:|---|
| transfer | 56,34% | 49,97% | 56,34% | 4,365 / 0,169 / 4,488 |
| fresh | 37,11% | 55,66% | 54,98% | 5,573 / 0,123 / 2,248 |
| blind | 59,79% | 72,05% | 71,07% | 3,176 / 0,070 / 0,704 |
| finalset | 57,37% | 56,11% | 57,68% | 5,552 / 0,260 / 5,451 |

Medianas de três repetições em ordem embaralhada, semente 18843. Tempo de parede inclui formação da memória, seleção, inferência quando acionada, verificação e pontuação. Entrada em memória e inicialização compartilhada de 0,046 s fora das medições. live.jsonl registra por arquivo acertos, chamadas e escolhas normalizadas. Em finalset, 18 acertos adicionais em um arquivo e duas perdas em outro explicam a vantagem de 16 no total. A política adaptativa custa mais e acerta menos que fold nos dois lotes sintéticos. Contra online42, a razão de medianas em blind é 4,51×, com regressão de tempo no histórico. Não promover como ganho geral. Próximo controle necessário é um preditor de sufixos otimizado com o mesmo acesso ao fluxo e um novo lote intocado.

Guard.lean prova propriedades da atualização do saldo e uma implicação do critério de promoção em validação. Não certifica a implementação, a generalização ou os tempos.
