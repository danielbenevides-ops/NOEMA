# Como verificar a migração para .noe

## Ponto de partida

Em `language/noema_lang.py`, Mind recalcula nós sujos sob demanda. Em `language/compiler.py`, compile_noe gera C++ e recalcula todos os descendentes a cada mudança. Ambos usam o parser do Python. A linguagem atual descreve grafos acíclicos com entradas inteiras, soma, subtração e multiplicação. Ela expressa a margem de `rank.noe`, mas ainda não consegue ler e compilar um programa arbitrário. Importar compiler.py já grava arquivos, compila e executa um benchmark. Isolar esse ensaio antes de usar o módulo como ferramenta de construção.

## Etapas e critérios de aceitação

1. **Fixar a semântica.** Especificar gramática, diagnósticos e atualização de entradas. Resolver a diferença entre inteiros Python e `long long` do C++ com aritmética exata ou limites verificados em cada intermediário. Definir quando erros aparecem. Validar entradas explicitamente mesmo com asserções desativadas.
2. **Estabelecer uma referência.** Comparar ambos os caminhos com uma recomputação completa independente. Exigir zero divergências de valores observáveis e erros em todos os testes de fronteira e em 10 mil grafos gerados com sementes publicadas. Cobrir dependências em diamante, entradas repetidas, leituras parciais, nomes duplicados, referências futuras e estouro. Medir contagens de avaliação separadamente.
3. **Criar a semente.** Implementar em uma ferramenta externa mínima um subconjunto com bytes, coleções, chamadas, desvios, iteração e interface explícita de entrada e saída. Nele escrever o leitor, o analisador, o interpretador e o emissor de código em .noe. Repetir a bateria de conformidade para cada recurso novo.
4. **Verificar a autocompilação.** A semente produz C1 a partir do compilador .noe. C1 compila a mesma fonte para produzir C2 e C2 produz C3. Fixar alvo, opções e ambiente. Exigir C2 e C3 idênticos byte a byte em duas construções limpas, com hashes publicados. Executar a suíte também no interpretador .noe. Registrar qualquer dependência restante de C++, montador, ligador ou máquina virtual.
5. **Migrar o agente por componente.** Fixar a revisão original, começar pela ordenação e comparar empates, bloqueios, memória e ações em sessões reproduzíveis. Isolar efeitos externos e reproduzir respostas do modelo. Exigir zero diferenças não especificadas e reversão testada. Só declarar autonomia de Python após reconstruir com C2 e executar o ciclo completo em ambiente sem Python.

## Limites de confiança

Um ponto fixo demonstra reprodutibilidade sob as condições escolhidas. Um erro comum pode sobreviver a todas as gerações. Repetir a construção com outra implementação independente da semente e confrontar os artefatos no mesmo alvo. Para uma garantia formal, demonstrar que cada transformação preserva a semântica observável e explicitar a base confiável restante. A equivalência com respostas gravadas cobre apenas os cenários reproduzidos. Nenhuma dessas etapas demonstra consciência ou ganho de velocidade.
