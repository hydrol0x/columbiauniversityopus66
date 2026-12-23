#!/bin/bash
L=$(dirname $0); ninja -C build 2>&1 | grep -E "error|FAILED"; cp shaders/clouds.frag /tmp/cl.keep; rm -rf $L/pt; mkdir -p $L/pt
one() { LIGHT=1 $L/shots.sh $L/d3.txt $L/pt_$1 480 270 6 512 > $L/pt/$1.log 2>&1; for f in $L/pt_$1/*.jpg; do mv $f $L/pt/$(basename $f .jpg)_$1.jpg; done; rmdir $L/pt_$1; }
one 0
sed -i 's/vec3 Ls = E \* I \* 1.9 + (up + E \* max(0., S.z) \/ PI \* .8)/vec3 Ls = (up)/' shaders/clouds.frag; one 1noE
cp /tmp/cl.keep shaders/clouds.frag; sed -i 's/dn \* (.75/0. * dn * (.75/' shaders/clouds.frag; one 2nodn
cp /tmp/cl.keep shaders/clouds.frag; sed -i 's/vec3 L = E \* (.060/vec3 L = 0. * E * (.060/' shaders/clouds.frag; one 3noveil
cp /tmp/cl.keep shaders/clouds.frag; sed -i 's/, Eg = airTrans/; up = zen * lum3(hz) \/ lum3(zen) * .5 + zen * .5; hz = up; vec3 Eg = airTrans/; s/^void main() {/float lum3(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }\nvoid main() {/' shaders/clouds.frag; one 4zen
cp /tmp/cl.keep shaders/clouds.frag; grep -h "ERROR\|error" $L/pt/*.log | head
