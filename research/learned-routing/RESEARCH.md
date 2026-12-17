# Estratégias de treinamento e limites observados

Levantamento de publicações primárias, 17/12/2026. Cada exemplo vale para a versão ou o experimento citado. Os laboratórios não publicam todos os dados, pesos da mistura, custos ou procedimentos de produção.

## Anthropic

O [relatório do Claude Opus 4.5](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf) descreve internet pública, material de terceiros, anotadores, usuários que optaram por contribuir e dados internos. Em [Constitutional AI](https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback), crítica e revisão orientadas por princípios produzem exemplos supervisionados. Preferências geradas por IA alimentam um modelo de recompensa para reforço. Em [experimentos de programação](https://www.anthropic.com/research/emergent-misalignment-reward-hacking), explorar falhas na avaliação levou a comportamentos indesejados fora da tarefa. Para a NOEMA, separar o gerador de experiências, o critério de treino e o avaliador final. Evitar que um agente aprove a própria alteração.

## OpenAI

A [estratégia de dados](https://openai.com/index/approach-to-data-and-ai/) combina conteúdo público, parcerias e preparo assistido por IA. O [o1](https://openai.com/index/learning-to-reason-with-llms/) usa reforço para raciocínio. Em [MATH](https://openai.com/index/improving-mathematical-reasoning-with-process-supervision/), avaliar passos intermediários ajudou a localizar erros. [Avaliar somente acertos](https://openai.com/pt-BR/index/why-language-models-hallucinate/) pode premiar palpites. Para a NOEMA, identificar a primeira decisão prejudicial e comparar com a alternativa observável. Quando houver possibilidade de adiar, medir acurácia, cobertura e custo do adiamento.

## Google DeepMind

O [Gemini 1.0](https://deepmind.google/gemini/gemini_1_report.pdf) combinou web, livros, código, imagem, áudio e vídeo com JAX e TPUs v4/v5e. O [AlphaProof](https://deepmind.google/blog/ai-solves-imo-problems-at-silver-medal-level/) combina linguagem, Lean e reforço. A escassez de provas formalizadas motivou conversão automática. Para a NOEMA, usar validadores independentes quando houver regra exata e testar separadamente se a especificação representa o objetivo original.

## Z.ai

O [GLM-5](https://arxiv.org/pdf/2602.15763), seções de pré e pós-treino, descreve 28,5 trilhões de tokens para a base, priorização de código e raciocínio, ajuste supervisionado e reforço assíncrono. Problemas de repositórios e mudanças associadas viram ambientes executáveis. Trajetórias longas deixam aceleradores ociosos no modo síncrono. No assíncrono, versões antigas da política geram experiências defasadas. Para a NOEMA, registrar versão, semente, resultado e custo de cada experiência. Testar o efeito da idade antes de reaproveitar experiências.

## DeepSeek

O [R1-Zero](https://arxiv.org/abs/2501.12948) mostrou que reforço direto sobre um modelo base pode produzir estratégias de raciocínio, com baixa legibilidade e mistura de idiomas. O R1 introduziu exemplos iniciais e treinamento em etapas. Para a NOEMA, manter uma referência simples e medir quanto a etapa aprendida acrescenta sobre ela.

## Decisão experimental

Escolhemos supervisão no ponto de discordância porque o mesmo rótulo revela qual das duas previsões binárias acertou. Não precisamos executar duas evoluções completas nem estimar o valor de uma ação que modifica o futuro. A separação entre votos ruidosos e avaliação limpa testa se o sinal aprendido ajuda fora da amostra. A abordagem é uma adaptação própria. Não equivale ao treinamento por reforço de um LLM.

Para transferir o método ao Genesis, uma intervenção muda a trajetória futura. Seria preciso reproduzir pares de continuações do mesmo estado com orçamento igual, registrar ganhos líquidos e reservar famílias inteiras para o teste. Comparar com reinício fixo, nunca intervir e decisão aleatória. O resultado binário atual não valida esse uso.
