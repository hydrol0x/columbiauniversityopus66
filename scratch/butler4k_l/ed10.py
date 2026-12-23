p='src/area_lettering.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R('''static const float W[8] = {3.69f, 6.49f, 5.94f, 3.20f, 5.40f, 7.56f, 3.90f, 3.74f}; const std::string id = std::string("butler_n_") + N[k][0]; float full = 0; if (k < 8) full = W[k]; else if (int p = w.proto(id); p >= 0) { float hi = 0; for (auto& v : w.protos[size_t(p)].lod[0].v) hi = std::max(hi, v.p.x); full = 2 * hi * 1.34f; }
        inscribe(w, id.c_str(), {{N[k][1], .62f, 0, -.31f, full}}, butler, M_LIMESTONE, INCISED, -.0025f, .014f); }''','''static const float W[18] = {3.62f, 6.36f, 6.01f, 3.35f, 5.58f, 7.54f, 3.84f, 3.77f, 4.5f, 4.9f, 7.8f, 5.1f, 3.7f, 4.3f, 5.5f, 4.3f, 7.6f, 6.4f};
        inscribe(w, (std::string("butler_n_") + N[k][0]).c_str(), {{N[k][1], .63f, 0, -.315f, W[k]}}, butler, M_LIMESTONE, INCISED, -.0025f, .014f); }
    // two names under each window of the reading room, east to west (1744 and 1748 s, drone films); the two eastern pairs are hidden by columns in every film: the names that complete the row
    static const char* P[12][2] = {{"GEORGE WASHINGTON", "BENJAMIN FRANKLIN"}, {"JOHN ADAMS", "THOMAS JEFFERSON"}, {"ALEXANDER HAMILTON", "JOHN JAY"}, {"JAMES MADISON", "JOHN MARSHALL"}, {"JOHN QUINCY ADAMS", "HENRY CLAY"}, {"DANIEL WEBSTER", "ABRAHAM LINCOLN"}, {"JONATHAN EDWARDS", "WASHINGTON IRVING"}, {"JAMES FENIMORE COOPER", "WILLIAM CULLEN BRYANT"}, {"RALPH WALDO EMERSON", "NATHANIEL HAWTHORNE"}, {"HENRY WADSWORTH LONGFELLOW", "EDGAR ALLAN POE"}, {"HENRY DAVID THOREAU", "HERMAN MELVILLE"}, {"WALT WHITMAN", "MARK TWAIN"}};
    for (int k = 0; k < 12; k++) { auto fit = [](const char* t) { return std::min(2.12f, .112f * float(std::string(t).size()) + .04f); }; inscribe(w, ("butler_p" + std::to_string(k)).c_str(), {{P[k][0], .150f, 0, .050f, fit(P[k][0])}, {P[k][1], .150f, 0, -.200f, fit(P[k][1])}}, grime(butler, .92f)); }''')
R(' What could not be read is left blank: Butler\'s small panels of two names each, the middle frieze',' What could not be read is left blank: the middle frieze')
open(p,'w').write(s)
p='src/b_butler.cpp'; s=open(p).read()
import re
print(re.findall(r'text3d\(w, std::string\("butler_n_"\)[^;]*;',s))
s=s.replace('YF + .02f, 61.15f}, PI, ink)','YF + .026f, 61.15f}, PI)'); 
open(p,'w').write(s)
