V=/tmp/claude-0/s/948675706019/scratchpad/m5/var; cp shaders/gbuffer.frag /tmp/keep.frag
for k in min par edge silt large leaf; do cp $V/$k.frag shaders/gbuffer.frag; QUICK=10 timeout 150 xvfb-run -a ./build/morningside --bench --size 3024 1800 > $V/$k.log 2>&1; done
cp /tmp/keep.frag shaders/gbuffer.frag; cp $V/base.frag shaders/gbuffer.frag; NOWEATHER=1 QUICK=10 timeout 150 xvfb-run -a ./build/morningside --bench --size 3024 1800 > $V/wx.log 2>&1
