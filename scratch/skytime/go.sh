#!/bin/bash
# go.sh LIST OUT COLS W H FRAMES TEX: render, look for shader errors, contact sheet
S=/tmp/claude-0/s/948675706019/scratchpad; W=$S/skytime; LINES_=400 $S/slot $W/shots.sh $1 $2 ${4:-960} ${5:-540} ${6:-4} ${7:-512} > $W/log.txt 2>&1; grep -iE -A6 "error|incomplete|missing|segm" $W/log.txt | head -20
python3 $W/sheet.py $W/sh.jpg ${3:-3} $((1920/${3:-3})) $(awk '{print "'$2'/"$1".jpg"}' $1)
