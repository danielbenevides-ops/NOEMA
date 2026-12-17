# Genesis 036 · Três T4 opcionais no Modal

Preparação para uma execução única, isolada da produção. Nenhum serviço, agendamento ou recurso remoto foi criado nos testes. Não há conexão direta com o processo da VM. Os resultados ficam em um Volume do Modal, sem importar vencedores automaticamente na NOEMA.

## População 10× · perfil atual

O padrão passa de 2.048 a 20.480 candidatos, com 2.560 elites e 17.920 filhos. O limite continua em 96 gerações de 256 exemplos. A primeira geração avalia 5.242.880 pares candidato–exemplo. O campo scored conta avaliações de genomas, incluindo eventuais duplicatas. A parada antecipada reduz o trabalho total. A seção de transferências abaixo descreve o perfil anterior de 2.048.

[Genesis_10x.ipynb](Genesis_10x.ipynb) incorpora o motor e a biblioteca para importação no Kaggle. Selecione GPU e execute todas as células. Requer CuPy compatível, sem Modal. Usa até duas GPUs disponíveis e separa 448 ensaios por dispositivo sem duplicá-los. O prazo de 20 minutos interrompe a busca entre gerações. Salve os arquivos de saída e encerre a sessão. A retomada depende dos checkpoints ainda estarem presentes.

A partir de research/genesis-rsi execute python3 cycle036/make_notebook.py para regenerar o notebook, python3 cycle036/test_notebook.py para simular duas filas em CPU e python3 cycle036/test_scale.py para reproduzir [os registros CPU](scale_cpu.jsonl). No teste x86-64 com semente 40001, os dois perfis resolveram as 14 tarefas. Foram 32.256 e 286.720 avaliações respectivamente, com parada na primeira geração em todas as tarefas no perfil maior. Uma semente não estabelece ganho de capacidade. Nenhum resultado em GPU real foi medido.

## Hipótese

Avaliar 2.048 genomas × 256 exemplos por lote pode amortizar o custo de transferência. O kernel usa as 12 tabelas do 035. O host escolhe os 256 melhores por erro absoluto, preserva a elite e substitui um byte aleatório por filho. Cada ensaio termina ao zerar o erro de treino ou após 96 gerações. Cada vencedor passa pelos 65.536 pares em CPU e GPU. Divergência aborta a partição. Sucesso requer acerto integral.

A busca difere do 035 em população, mutação, pontuação e amostragem. Para medir ganho de GPU, executar o mesmo algoritmo e sementes com avaliadores CPU e GPU, incluindo transferências e validação. Relatar tempo por solução, falhas, custo e pior tarefa. Não há aceleração medida ainda.

## Validação local gratuita

Na pasta research/genesis-rsi com Python 3.11+, NumPy e g++ com C++20 e suporte a 256 threads disponíveis, execute `python3 cycle036/test_cpu.py`. O teste usa o interpretador recursivo do 028 com alvos unsigned do 034. Passaram em x86-64 as 14 fórmulas, 12 tabelas e 32 genomas aleatórios (semente 36) em toda a grade. A primeira comparação detectou y³ no alvo 12, corrigido para y⁴. Também passaram repetibilidade, parada, 4.200 pares distintos e simulação do lançador. O teste simula em C++ o interpretador e a redução CUDA, incluindo barreiras entre 256 threads. SDK, imagem, NVRTC, hardware, persistência e concorrência remota ainda precisam de validação.

## Redução de transferências

A versão inicial enviava 49.152 bytes de genomas e 512 bytes de exemplos e recebia 524.288 bytes de previsões a cada geração. A nova versão carrega exemplos e 256 alvos uma vez por ensaio. Um bloco de 256 threads soma os erros de um genoma. O máximo é 65.280, representável em uint16. A seleção estável, o sorteio e a mutação continuam na CPU, preservando o gerador e o desempate.

| Treino | Envio e retorno em bytes | Candidatos avaliados |
|---|---:|---:|
| Anterior por geração | 573.952 | 2.048 |
| Nova primeira geração | 54.016 | 2.048 |
| Cada geração seguinte | 46.592 | 1.792 |

Após a primeira geração, 256 elites inalteradas reutilizam as pontuações. Isso exige alvos, amostras e funções fixos no ensaio. A redução de 91,88% nos bytes de treino por geração posterior exclui protocolo, preparação, validação final e checkpoints. O tempo e o custo só podem ser medidos em hardware real. Para a comparação local, as duas rotas de evolução usam as mesmas sementes 40001–40014, 32 candidatos e até 5 gerações nas 14 tarefas. Validamos também o máximo de erro em ambos os sentidos, redução mista e cancelamento simulado. Cada GPU terá de comparar pontuações contra a CPU antes da busca.

## Simulação offline

Na pasta research/genesis-rsi execute `python3 cycle036/launch.py --minutes 480 --workers 3`. Sem confirmação o lançador apenas calcula a estimativa local e sai antes de importar o Modal. Por padrão simula uma T4 por cinco minutos. Não há agendamento ou retomada automática.

## Operação futura somente com autorização de gasto

Em ambiente privado com Modal 1.x e autenticação própria, use launch.py com os parâmetros de duração e quantidade, adicionando explicitamente `--confirm-paid` e `--budget-cents` em centavos de dólar. Comece com uma única placa e prazo curto. O lançador precisa ficar online até o fim. Não use modal run ou deploy neste módulo. Não execute sessões simultâneas.

O cálculo local usa as tarifas consultadas em 17/12/2026 em USD por segundo para T4 (0,000150), um núcleo (0,0000131) e dois GiB (2 × 0,00000222). Soma 60 segundos de margem por worker e arredonda para cima. Reconfira os preços antes de usar. É uma verificação de admissão, sem garantia de teto da fatura. Uso excedente, preparação, encerramento, armazenamento e rede podem custar mais.

O prazo comum é de 1 a 480 minutos, incluindo espera dos workers, com reserva de 20 segundos para salvar. A inicialização tem limite de 180 segundos. A cada erro de despacho ou resposta, prazo excedido no cliente ou 140 ensaios consecutivos sem solução por worker, o lançador solicita cancelamento do grupo. O limiar experimental cobre dez voltas das 14 tarefas. Pode interromper uma busca útil com baixa taxa de sucesso. Cancelamento depende da conexão e pode perder resultados pendentes. Confira o painel após falhas. O relógio do cliente e o dos workers devem estar sincronizados.

Cada contêiner solicita uma T4. A disponibilidade simultânea depende do Modal. Semente = 40001 + 3 × rodada + partição, tarefas 0–13 por rodada. Cada chamada começa do zero. O identificador impresso separa as sessões. O primeiro resultado, lotes de até 512 e intervalos de aproximadamente dois minutos geram arquivos JSON incrementais, com esvaziamento ao sair normalmente. Uma interrupção pode perder o lote corrente. Não há retomada automática. Em caso de preempção, deduplicar por tarefa e semente. Para interromper, use o painel do Modal ou `modal app stop <APP_ID>`.

Baixe a pasta de uma sessão com `modal volume get noema-genesis-036 /<RUN_ID> ./resultados`. Verifique as três partições antes de consolidar. Não some os campos cumulativos de cada checkpoint. Valide os genomas de forma independente antes de promover qualquer candidato. Remova dados remotos pelo painel apenas após verificar o arquivo local.

[GPUs](https://modal.com/docs/guide/gpu) · [Aplicações](https://modal.com/docs/guide/apps) · [Volumes](https://modal.com/docs/sdk/py/latest/Volume) · [Preços](https://modal.com/pricing)
