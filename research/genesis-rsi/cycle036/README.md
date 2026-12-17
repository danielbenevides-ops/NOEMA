# Genesis 036 · Três T4 opcionais no Modal

Preparação para uma execução única, isolada da produção. Nenhum serviço, agendamento ou recurso remoto foi criado nos testes. Não há conexão direta com o processo da VM. Os resultados ficam em um Volume do Modal, sem importar vencedores automaticamente na NOEMA.

## Hipótese

Avaliar 2.048 genomas × 256 exemplos por lote pode amortizar o custo de transferência. O kernel usa as 12 tabelas do 035. O host escolhe os 256 melhores por erro absoluto, preserva a elite e substitui um byte aleatório por filho. Cada ensaio termina ao zerar o erro de treino ou após 96 gerações. Cada vencedor passa pelos 65.536 pares em CPU e GPU. Divergência aborta a partição. Sucesso requer acerto integral.

A busca difere do 035 em população, mutação, pontuação e amostragem. Para medir ganho de GPU, executar o mesmo algoritmo e sementes com avaliadores CPU e GPU, incluindo transferências e validação. Relatar tempo por solução, falhas, custo e pior tarefa. Não há aceleração medida ainda.

## Validação local gratuita

Na pasta research/genesis-rsi com Python 3.11+, NumPy e g++ disponíveis, execute `python3 cycle036/test_cpu.py`. O teste usa o interpretador recursivo do 028 com alvos unsigned do 034. Passaram em x86-64 as 14 fórmulas, 12 tabelas e 32 genomas aleatórios (semente 36) em toda a grade. A primeira comparação detectou y³ no alvo 12, corrigido para y⁴. Também passaram repetibilidade, parada, 4.200 pares distintos e simulação do lançador. O teste compila o corpo CUDA como C++ sequencial. SDK, imagem, NVRTC, hardware, persistência e concorrência remota ainda precisam de validação.

## Operação futura somente com autorização de gasto

1. Em ambiente virtual privado instale `python -m pip install 'modal>=1.1,<2'` e autentique com `python -m modal setup`. Não coloque tokens no repositório. Verifique saldo, cotas, preços e limite da conta.
2. O comando abaixo solicita recursos pagos. Comece com dez minutos somente após autorização. Omitir a confirmação impede o despacho dos workers. O próprio CLI pode inicializar recursos antes de chamar o lançador, portanto para testes gratuitos use apenas test_cpu.py.
3. Para uma sessão maior, ajuste os minutos entre 1 e 480. O prazo começa no lançador, inclui a espera dos workers e tem margem de 20 segundos. Não é um teto financeiro. Inicialização, encerramento, persistência, CPU, memória e armazenamento podem gerar cobranças adicionais. O limite de três contêineres é por aplicação. Evite execuções simultâneas.

```sh
modal run --detach cycle036/night.py --minutes 10 --confirm-paid
```

Cada contêiner solicita uma T4. A disponibilidade simultânea depende do Modal. Semente = 40001 + 3 × rodada + partição, tarefas 0–13 por rodada. Cada chamada começa do zero. O identificador impresso separa as sessões. O primeiro resultado, lotes de até 512 e intervalos de aproximadamente dois minutos geram arquivos JSON incrementais, com esvaziamento ao sair normalmente. Uma interrupção pode perder o lote corrente. Não há retomada automática. Em caso de preempção, deduplicar por tarefa e semente. Para interromper, use o painel do Modal ou `modal app stop <APP_ID>`. Fechar o terminal com --detach não cancela a execução.

Baixe a pasta de uma sessão com `modal volume get noema-genesis-036 /<RUN_ID> ./resultados`. Verifique as três partições antes de consolidar. Não some os campos cumulativos de cada checkpoint. Valide os genomas de forma independente antes de promover qualquer candidato. Remova dados remotos pelo painel apenas após verificar o arquivo local.

[GPUs](https://modal.com/docs/guide/gpu) · [Aplicações](https://modal.com/docs/guide/apps) · [Volumes](https://modal.com/docs/sdk/py/latest/Volume) · [Preços](https://modal.com/pricing)
