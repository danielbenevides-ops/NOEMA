# Histórico experimental da frente Agents · #6

Cópia dos protótipos do laboratório ARM em 17/12/2026. Os módulos de coordenação, testes e provas já presentes no PR #9 continuam nos diretórios superiores. Não executar os arquivos em lote. Alguns scripts escrevem arquivos ao importar e dependem de caminhos locais, GGUF ou bibliotecas específicas da VM. Os pesos, bancos, serviços, credenciais e logs operacionais ficam fora do repositório.

- Linguagem reativa em noema_lang.py e compiler.py. Os scripts geram demo.noe, native.noe, representação intermediária e C++ em diretório descartável. Usar apenas as entradas sintéticas incluídas. O protótipo não garante ausência de overflow no backend.
- Aprendizado e seleção em fixed_budget.cpp, policy_select.cpp, plastic.cpp, topology_learn.cpp, world*.cpp e demais experimentos independentes. Os dois arquivos *_results.txt são saídas numéricas históricas. Consultar os respectivos programas para a ordem das colunas.
- gguf.py e norms.py usam tensors.json no diretório atual nesta cópia. O primeiro tenta localizar um modelo na instalação local do Ollama.
- Verificação na VM com g++ 15.2, opção -std=c++20 -fsyntax-only para cada fonte C++ e Lean 4.12.0 para cada .lean isoladamente. Language.lean falhou com HMul Type Type na versão antiga. Após trocar Int * Int por Int × Int, ambos os teoremas compilaram sem axiomas. Nenhuma alteração no núcleo compartilhado.
- A suíte de coordenação no diretório original da VM passou em 49 testes via python3 -m unittest discover. Os protótipos C++ receberam checagem sintática. Isso não reproduz cada resultado histórico nem valida ganhos de velocidade.

O estudo de orçamento adaptativo fica em ../plasticity-20261217/. Revisão independente pendente.
