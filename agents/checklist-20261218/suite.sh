set -eu
export PYTHONDONTWRITEBYTECODE=1
fit=../lab41/round.j4CopB/lab41/fit.csv
for kind in transfer fresh blind finalset;do
 data=../lab41/round.j4CopB/lab41/transfer.csv
 if [ "$kind" != transfer ];then data="$kind.csv";fi
 for f in confidence continual curiosity integration recovery synthesis; do
   case $f in
     continual|synthesis) set -- "$fit" "$data" ;;
     *) set -- "$data" ;;
   esac
   nice -n 18 timeout 35 python3 -B "$f/run.py" "$@" > "$kind-$f.json"
 done
 nice -n 18 timeout 35 python3 -B recovery/v2.py "$data" > "$kind-recovery2.json"
done
