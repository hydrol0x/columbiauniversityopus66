#!/bin/bash
S=/tmp/claude-0/s/948675706019/scratchpad
ES=1 xvfb-run -a ./build/morningside --shots $S/dirt/es.txt /tmp/dirtes --size 640 400 --frames 2 2>&1 | grep -iE 'error|undecl|link|warn|static \+'; ./build/morningside --walk tests/walks.txt 2>&1 | grep -vE ' ok ' | tail -3
