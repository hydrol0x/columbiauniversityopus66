import sys; print('PY',sys.version.split()[0])
for m in ('fontTools','shapely','mapbox_earcut','numpy'):
    try: __import__(m); print('OK',m)
    except Exception as e: print('NO',m,e)
