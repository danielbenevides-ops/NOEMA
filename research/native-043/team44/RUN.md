# Reprodução na Oracle ARM64

GCC 15.2.0, Python 3 com biblioteca padrão. Os ensaios são extensões da instalação Native 0.43 da VM. O repositório sozinho não inclui os dados, previsões privadas, snapshots nem checkpoints. Os JSON do PR são as medições originais. Para rodar, use uma cópia nova deste diretório diretamente abaixo de /var/tmp/noema33. Preserve os originais e os relatórios anteriores. O exemplo assume que a cópia nova se chama equipe44-replay. Não executar se houver pressão de memória ou outra rodada ativa.

```bash
set -euo pipefail
cd /var/tmp/noema33
umask 077
d=equipe44-replay
test ! -e "$d/private"
test ! -e "$d/replica"
test ! -e "$d/shift"
ulimit -v 315000
run_native44() {
    nice -n 18 python3 -B "$d/$1.py" > "$d/$1.json"
}
run_native44 prepare44
run_native44 cycles44
run_native44 reference44
run_native44 replica44
run_native44 shift44
run_native44 prefix44
run_native44 restart44
run_native44 ingest44
nice -n 18 python3 -B "$d/test_ledger44.py"
for test in probe44 probe_new44 selective44 world44 reuse44; do
    run_native44 "$test"
done
```

Os scripts usam módulos Python da raiz, incluindo meta41, online42, adapt43, synth42, probe43, reuse43 e rules43. São necessários lab41 original e snapshots round.0OjYZ7 e round.mqgAhn, lab43/new e os dois diretórios scale com fontes, data e best. Os executáveis C de avaliação são compilados somente em diretório temporário, com os checkpoints referenciados por links físicos temporários. Use o mesmo sistema de arquivos. Os hashes em prepare44.json identificam fontes, não os checkpoints. Não há garantia de reprodução byte a byte após avanço dos treinos. replica_manifest.json é uma cópia do manifesto gerado em replica/manifest.json.

Sementes, posicionamento e número de avaliações estão nos geradores. Ordem de métodos aleatória com sementes 654+i, 421+4*rotação+i e 7741+4*rotação+i. Sondas 44003 e 44617. Síntese 44001 a 44008. Mundos 440000 + 1000*índice da família + índice da semente. Os testes de equivalência e tempo em C têm comandos nos arquivos kernel44.txt e speed44.txt. Não versionar as pastas temporárias, bancos privados ou entradas de inferência.

A VM mantém os resultados no diretório exclusivo team44.tCkgLj. O registro de execução é estático, sem alterações no cron. Não executar sobre essa cópia.
