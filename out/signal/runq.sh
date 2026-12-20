#!/bin/bash
# usage: runq.sh NAME waitpid set1 set2 ...
cd /home/user/-
name=$1; wp=$2; shift 2
while kill -0 $wp 2>/dev/null; do sleep 60; done
CH=ch1,ch2,ch3,ch4,ch5,ch6,final
for s in "$@"; do
  for try in 1 2 3 4 5 6; do
    if [ "$s" = intro ]; then
      TAA=8 python3 scripts/bl/story/signal/intro.py out/signal/intro station 677 1104 0.75 >> out/signal/logs/v3_intro.log 2>&1
      break
    fi
    left=$(cd scripts/bl/story/signal && python3 /home/user/-/out/signal/cnt.py 2>/dev/null | awk -v s=$s '$1==s{print $4-$2}')
    echo "$(date +%H:%M) $s left=$left try=$try" >> out/signal/logs/v3_$name.q
    [ "$left" = 0 ] && break
    TAA=6 python3 scripts/bl/story/signal/film.py $CH $s 0.5 2 >> out/signal/logs/v3_$s.log 2>&1
  done
done
echo done > out/signal/logs/v3_$name.done
