p='src/main.cpp'; s=open(p).read(); a='stbi_write_jpg((out + ".jpg").c_str(), W, H, 3, px.data(), 93);'
assert s.count(a)==1; s=s.replace(a,a+' if (getenv("LOSSLESS")) stbi_write_png((out + ".png").c_str(), W, H, 3, px.data(), W * 3);'); open(p,'w').write(s)
