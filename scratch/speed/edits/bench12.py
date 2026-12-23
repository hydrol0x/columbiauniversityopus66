p='src/bench.cpp'; s=open(p).read(); a='{"from above", "golden", 40, -420, 150, 96, -14, 62}};'; assert s.count(a)==1
s=s.replace(a,'''{"from above", "golden", 40, -420, 150, 96, -14, 62},
    {"South Lawn", "summer", 0, -178, 1.7f, 90, 2, 62}, {"Walk, summer", "summer", -60, -104.7f, 1.7f, 0, 4, 62}, {"Revson", "clear", 150, -30, 1.7f, 100, 5, 70}, {"air, summer", "summer", -200, -300, 180, 50, -25, 62}};'''); s=s.replace('visits eight places','visits twelve places').replace('about two minutes in all','about three minutes in all'); open(p,'w').write(s)
