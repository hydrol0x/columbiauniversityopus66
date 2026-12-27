#!/usr/bin/env python3
"""Real key presses and mouse in the real window: the map (M), the wheel (Q held) and each thing in it. usage: BARE=1 NOPICS=1 python3 tools/try_things.py OUTDIR [START COMMAND ...]   (needs Xvfb, ffmpeg, libXtst)"""
import ctypes, os, signal, subprocess, sys, time
out = os.path.abspath(sys.argv[1]); cmd = sys.argv[2:] or ['./build/morningside', '--silent', '--fresh', '--city', '-2', '--tex', '512', '--size', '800', '500']; os.makedirs(out, exist_ok=True); D = ':78'; env = dict(os.environ, DISPLAY=D, XDG_CONFIG_HOME=out + '/settings')
x = subprocess.Popen(['Xvfb', D, '-screen', '0', '800x500x24', '+extension', 'GLX'], stderr=subprocess.DEVNULL); time.sleep(2)
X, T = ctypes.CDLL('libX11.so.6'), ctypes.CDLL('libXtst.so.6'); X.XOpenDisplay.restype = ctypes.c_void_p; X.XStringToKeysym.restype = ctypes.c_ulong; d = ctypes.c_void_p(X.XOpenDisplay(D.encode())); t0 = time.time(); n = 0
log = open(out + '/log.txt', 'w'); g = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
def say(*a): print('%6.1f s' % (time.time() - t0), *a, flush=True)
def key(name, down): c = X.XKeysymToKeycode(d, ctypes.c_ulong(X.XStringToKeysym(name.encode()))); T.XTestFakeKeyEvent(d, c, down, 0); X.XFlush(d)
def tap(name): key(name, 1); time.sleep(1.2); key(name, 0); time.sleep(1.5)
def button(b, down): T.XTestFakeButtonEvent(d, b, down, 0); X.XFlush(d)
def move(dx, dy, k=6): [(T.XTestFakeRelativeMotionEvent(d, dx // k, dy // k, 0), X.XFlush(d), time.sleep(.25)) for _ in range(k)]
def look(what):
    global n; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'x11grab', '-video_size', '800x500', '-i', D, '-frames:v', '1', '-q:v', '3', '%s/%02d.jpg' % (out, n)], env=env); say('picture %d: %s' % (n, what)); n += 1
def take(dx, dy, what): key('q', 1); time.sleep(2.5); move(dx, dy); time.sleep(1.5); look('wheel, towards ' + what); key('q', 0); time.sleep(4); look(what + ' taken')
try:
    while g.poll() is None and time.time() - t0 < 600 and '\nfirst picture' not in open(out + '/log.txt').read(): time.sleep(1)
    T.XTestFakeMotionEvent(d, -1, 400, 250, 0); X.XFlush(d); time.sleep(8); button(1, 1); time.sleep(.5); button(1, 0); time.sleep(3); look('after the start')
    tap('m'); time.sleep(3); look('map'); button(4, 1); button(4, 0); time.sleep(3); look('map, wheel turned'); tap('m'); time.sleep(3); look('map shut')
    # four fields from the top clockwise
    take(0, -120, 'drone'); key('space', 1); time.sleep(5); key('space', 0); look('drone climbs'); tap('e'); time.sleep(3); look('drone away')
    take(120, 0, 'skateboard'); key('w', 1); time.sleep(6); key('w', 0); look('skateboard rolls'); tap('e'); time.sleep(3)
    take(0, 120, 'pogo stick'); time.sleep(3); look('pogo stick hops'); tap('e'); time.sleep(3)
    take(-120, 0, 'washer'); move(0, 120); button(1, 1); time.sleep(5); look('washer sprays'); button(1, 0); time.sleep(2); tap('q'); look('put away')
    say('the game', 'still runs' if g.poll() is None else 'ENDED with %s' % g.returncode)
finally:
    g.poll() is None and (g.send_signal(signal.SIGTERM), g.wait(20)); x.terminate()
