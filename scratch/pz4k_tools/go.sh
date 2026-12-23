#!/bin/bash
# go.sh TAG "SEC U V W H" ...   render those tour views, then make film|ours crops in $S/pulitzer4k/TAG
S=/tmp/claude-0/s/948675706019/scratchpad; T=$1; shift; V=""; for a in "$@"; do set -- $a; case " $V " in *" tour:$1 "*) ;; *) V="$V tour:$1";; esac; done
true
