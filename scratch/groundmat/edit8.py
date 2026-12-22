def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('tools/cook_ground.py',[
 ("seed, droop=0., size=(.8, 1.1)):","seed, mean, droop=0., size=(.8, 1.1)):"),
 ("    for q in (2, 6, 20, 60): k = cv2.GaussianBlur(cb,","    L = lin(np.clip(cb, 0, 1)); cb = srgb(L * (np.array(mean, F) / L[ab > .5].mean(0))) * ab[..., None]; c = cb.copy()      # to the colour measured in the footage\n    for q in (2, 6, 20, 60): k = cv2.GaussianBlur(cb,"),
 ("mm, 1024, 46, .92, 61)","mm, 1024, 46, .92, 61, (.103, .094, .051))"),("mm, 1024, 44, .90, 62, .6)","mm, 1024, 44, .90, 62, (.105, .150, .050), .6)")])
ed('src/trees.cpp',[("up ? Tint{uint8_t(b2 * 1.06f), uint8_t(b2 * .90f), uint8_t(b2 * 1.02f)} : Tint{uint8_t(b2 * .90f), uint8_t(b2 * .77f), uint8_t(b2 * .97f)}","up ? Tint{b2, b2, b2} : Tint{uint8_t(b2 * .93f), uint8_t(b2 * .93f), uint8_t(b2 * .93f)}")])
