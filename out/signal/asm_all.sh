#!/bin/bash
cd /home/user/-
S=scripts/bl/story/signal
python3 $S/assemble.py intro2 out/signal/intro out/signal/intro2_audio.wav out/signal/intro2.mp4 > out/signal/logs/v3_asm_intro2.log 2>&1 &
for c in ch1 ch2 ch3; do python3 $S/assemble_ch.py $c out/signal/aud_$c.wav out/signal/$c.mp4 > out/signal/logs/v3_asm_$c.log 2>&1; done &
for c in ch4 ch5 ch6 final; do python3 $S/assemble_ch.py $c out/signal/aud_$c.wav out/signal/$c.mp4 > out/signal/logs/v3_asm_$c.log 2>&1; done &
wait
echo done > out/signal/logs/v3_asm.done
