#!/bin/bash
for k in "$@"; do o=$(xvfb-run -a /tmp/glc_dirt /tmp/claude-0/s/948675706019/scratchpad/dirt/glc/$k.frag 2>&1); if ! grep -q "^whole:" <<<"$o"; then echo "$k: PROBE DID NOT RUN: ${o:0:200}"; elif grep -q error <<<"$o"; then echo "$k: FAILS"; grep error <<<"$o"; else echo "$k: ok"; fi; done; exit 0
