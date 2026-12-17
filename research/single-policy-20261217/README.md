# Frente 5 — crescimento e poda com um estado por política

Resultados na Oracle ARM64, GCC 15.2.0. O [histórico no PR 9](https://github.com/danielbenevides-ops/NOEMA/tree/765b74b678477338b41e533d36b918561890922b/agents/benchmarks/history-20261217/) inclui growth, plastic, prune e policy_select com a saída original. Os cinco blobs coincidem com a VM. O seletor antigo mantinha duas trajetórias. Aqui cada braço mantém apenas uma.

## Reprodução

Execute `bash reproduce.sh` com Bash, GCC C++17, Python 3 e coreutils. O script gera em diretório temporário três tabelas de 32.400 linhas de dados cada, compara os resumos e valida os SHA-256 dos dados brutos antes da limpeza. Cada linha bruta mede acertos e soma dos slots ativos antes da atualização. Os CSV publicados são os resumos.

| Ensaio | Sementes | Crescer | Podar | Aleatório | Adaptativo | Vitórias sobre os três |
|---|---|---:|---:|---:|---:|---:|
| pilot | 21000–21299 | 77,30% | 77,35% | 77,35% | 78,97% | 8/27 |
| replication | 31000–31299 | 77,23% | 77,21% | 77,24% | 78,83% | 7/27 |
| revision | 31000–31299 | 77,23% | 77,21% | 77,24% | 77,72% | 7/27 |

Médias simples sobre 27 condições. Na réplica o ganho sobre o melhor controle global foi 1,59 ponto percentual. Escolher retrospectivamente o melhor controle por condição dá vantagem média de 0,60 ponto ao controle. A maior queda da réplica foi 4,36 pontos na família 2 com 40% de ruído e período 137. A revisão usa a evidência acumulada na ativação e exige utilidade baixa para podar. Perdeu 1,11 ponto frente à versão inicial nas mesmas sementes. Manter como experimento.

## Protocolo e limites

- A cada 6.000 passos por trajetória, pontuamos os últimos 5.500. Cada braço recebe o mesmo contexto entre 16 possíveis e, após prever, o mesmo rótulo com ruído. Só a avaliação usa a verdade limpa. O período alterna a tabela de rótulos aleatória com +1 (família 0), a tabela invertida (1) ou −1 (2).
- Modos 0 e 1 reproduzem as regras de crescimento e poda de prune.cpp. O 2 sorteia limiar e permissão de poda. O 3 acumula observações assinadas por contexto, ativa quando há evidência contrária à raiz e desativa quando há concordância. Os limiares são manuais. Não há treino de um metaescalonador nem transferência entre sementes.
- Cada braço tem 328 bytes de estado nesta VM, uma atualização de contexto e uma de raiz por passo. Os candidatos são calculados no mesmo código. Slots ativos medem uso lógico. Não medimos igualdade de instruções, tempo ou energia.
- Acurácias em %, slots médios, best_control como índice e delta_pp contra o melhor controle da linha. Intervalos t aproximados pareados por semente, descritivos, sem correção pela seleção do controle ou por testes múltiplos. Sementes compartilhadas entre condições. A réplica testa novas sementes nas mesmas famílias sintéticas.
- Os dois scripts em legacy são auxiliares históricos independentes com proteção contra execução na importação. model_probe.py consulta Ollama local. validate.py requer tensors.json local de confiança e o ambiente GGML original para Q4_K com 2048 colunas. Não fazem parte da reprodução. Não incluímos modelos, arquivos gerados pelo compilador experimental ou binários.
