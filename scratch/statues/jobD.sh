#!/bin/bash
cd /tmp/claude-0/s/948675706019/scratchpad/statues; . ../env.sh; date
timeout 230 ven/bin/python fmsim.py 2>&1 | grep -v "^\[W\|^W2" | tail -9
timeout 230 ven/bin/python -c "
import simjob as J,numpy as np
z=np.load('fc_sim.npz'); C=J.cams(J.S+'fc_sfm/0'); J.run('fc',[min(C,key=lambda n:abs(n-q)) for q in (11178,11268,11358,11478)],dict(s=float(z['s']),R=z['R'],t=z['t']),rounds=3)" 2>&1 | grep -v "^\[W\|^W2" | tail -9
timeout 200 ven/bin/python curlfit.py 100 2>&1 | grep -v "^\[W\|^W2" | tail -20; date
