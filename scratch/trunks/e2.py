import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ed.py').read())
s=open('shaders/bark.glsl').read(); a=s.index("        if (!ridged && r > .10) {"); b=s.index("        if (ridged) { alb *= mix(1., .82")
s=s[:a]+"""        if (!ridged && r > .05) {      // smooth bark that has grown old: matt; short corky lenticels in loose rows round the trunk, a finger wide at most; near the ground the skin has burst into small plates (the sheet of old bark)
            float k = smoothstep(.05, .16, r), fine = k * smoothstep(9., 3., dist), y = z + .035 * n1 + .008 * vnoise(vec2(st.x * 9., z * 4.)); vec2 q = vec2(st.x * 46., y * 150.), e = vec2(0., .45); float row = smoothstep(.42, .66, vnoise(vec2(st.x * 7., y * 21.) + 3.) * .7 + .3 * n2), b0 = vnoise(q) * .7 + .3 * vnoise(q * 2.3 + 7.), b1 = vnoise(q + e) * .7 + .3 * vnoise((q + e) * 2.3 + 7.);
            float cork = smoothstep(.50, .70, b0) * row, lip = smoothstep(.52, .68, b1) * row - cork; alb *= 1. - .16 * k * smoothstep(.55, .3, n2) * row; alb = mix(alb, alb * vec3(1.42, 1.24, 1.05), .55 * fine * cork) * (1. - .45 * fine * max(lip, 0.)); N = normalize(N + B * (b1 - b0) * .8 * fine * row); rough = mix(rough, .93, .8 * k);
            float f = smoothstep(.40, .60, clamp(1.05 - z * .95, 0., 1.) * .62 + .30 * n1 + .34 * n2 - .10) * smoothstep(.07, .13, r);
            if (f > .003) { vec4 ms = texelFetch(uMat, ivec2(0, BARKSC), 0), o = textureGrad(uAlb, vec3(st, ms.w), gx, gy); vec2 nb = nrmG(vec3(st, ms.w), gx, gy).xy * 2. - 1.; f *= smoothstep(-.1, .25, f * 1.2 - 1. + o.a + .35 * f); float g = dot(o.rgb, vec3(.35, .5, .15)); alb = mix(alb, alb * clamp(g / .30, .42, 1.5) * .92, f); N = normalize(mix(N, normalize(gN + T * nb.x + B * nb.y), f)); ao *= mix(1., .55 + .45 * smoothstep(.2, .6, o.a), f); }
            float gum = smoothstep(.80, .86, wn(8.7)) * step(z, 2.2) * smoothstep(.10, .14, r); alb = mix(alb, vec3(.085, .034, .010), .75 * gum); rough = mix(rough, .38, .7 * gum);      // drops of resin
        }
"""+s[b:]
# moss in the forks and earth at the foot, for every kind
s=s.replace("""      // algae on the backs of the plates; the furrows stay damp and dark
    }
""","""      // algae on the backs of the plates; the furrows stay damp and dark
        float moss = smoothstep(.30, .85, gN.z + .5 * (n2 - .5)) * smoothstep(.42, .62, n1 * .5 + n2 * .5) * smoothstep(.05, .12, r) * step(.2, z); alb = mix(alb, vec3(.060, .072, .026) * (.6 + .8 * c.a), .55 * moss); rough = mix(rough, .95, moss);      // what falls into the forks stays there
    }
    float dirt = smoothstep(.27, .07, z - .16 * (n2 - .5) - .08 * (vnoise(vec2(st.x * 31., z * 22.)) - .5)); alb = mix(alb, vec3(.075, .056, .041), .62 * dirt); rough = mix(rough, .96, dirt); ao *= 1. - .45 * smoothstep(.17, .05, z);      // rain throws earth against the foot, and little light reaches the last hand's breadth above the ground
""",1)
open('shaders/bark.glsl','w').write(s)
