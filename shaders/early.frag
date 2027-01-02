// The still world's depth, laid down before its surfaces: the long surface shader then runs once for a pixel, not for walls that others hide afterwards. Near by, corners are cut round
// (cornerCut) and let see what is behind them, so there a strip along every outside edge is left out.
in vec4 vEd;
void main() {
#if TIER > 1
    if (gl_FragCoord.w > 1. / 36. && any(lessThan(abs(vEd - .12), vec4(.14)))) discard;
#endif
}
