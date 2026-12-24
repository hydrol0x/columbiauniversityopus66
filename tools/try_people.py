#!/usr/bin/env python3
"""Plays the real game with real key presses on a screen of its own: starts it without options, opens the menu with Esc, sets Graphics > People to "As filmed", off and on again, closes it and walks a little.
usage: try_people.py OUTDIR [START COMMAND ...]      (needs Xvfb, ffmpeg and libXtst; the command defaults to ./build/morningside --silent). The pictures 0..n show what a player sees; the settings go to OUTDIR, not to the player's own."""
import ctypes, os, signal, subprocess, sys, time
out = os.path.abspath(sys.argv[1]); cmd = sys.argv[2:] or ['./build/morningside', '--silent']; os.makedirs(out, exist_ok=True); D = ':77'; env = dict(os.environ, DISPLAY=D, XDG_CONFIG_HOME=out + '/settings')
x = subprocess.Popen(['Xvfb', D, '-screen', '0', '1280x720x24', '+extension', 'GLX'], stderr=subprocess.DEVNULL); time.sleep(2)
X, T = ctypes.CDLL('libX11.so.6'), ctypes.CDLL('libXtst.so.6'); X.XOpenDisplay.restype = ctypes.c_void_p; X.XStringToKeysym.restype = ctypes.c_ulong; d = ctypes.c_void_p(X.XOpenDisplay(D.encode())); t0 = time.time(); n = 0
log = open(out + '/log.txt', 'w'); g = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
def say(*a): print('%6.1f s' % (time.time() - t0), *a, flush=True)
def key(name, down): c = X.XKeysymToKeycode(d, ctypes.c_ulong(X.XStringToKeysym(name.encode()))); T.XTestFakeKeyEvent(d, c, down, 0); X.XFlush(d)
def tap(name): key(name, 1); time.sleep(.2); key(name, 0); time.sleep(.9)      # short: from .35 s on the menu takes it for a held key and goes on by itself
def click(x, y): T.XTestFakeMotionEvent(d, -1, x, y, 0); X.XFlush(d); time.sleep(.4); T.XTestFakeButtonEvent(d, 1, 1, 0); X.XFlush(d); time.sleep(.25); T.XTestFakeButtonEvent(d, 1, 0, 0); X.XFlush(d); time.sleep(.9)
def turn(dx): [(T.XTestFakeRelativeMotionEvent(d, 20 if dx > 0 else -20, 0, 0), X.XFlush(d), time.sleep(.03)) for _ in range(abs(dx) // 20)]; time.sleep(.8)
def look(what):
    global n; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'x11grab', '-video_size', '1280x720', '-i', D, '-frames:v', '1', '-q:v', '3', '%s/%d.jpg' % (out, n)], env=env); say('picture %d: %s' % (n, what)); n += 1
try:
    while g.poll() is None and time.time() - t0 < 900 and 'first picture' not in open(out + '/log.txt').read(): time.sleep(1)
    T.XTestFakeMotionEvent(d, -1, 640, 360, 0); X.XFlush(d); time.sleep(25); look('after the start, People off')
    def kept(): return ''.join(open(os.path.join(a, b)).read() for a, _, c in os.walk(out + '/settings') for b in c)
    for k in range(9):      # rows come and go, and a machine that stalls can swallow a key: what the game keeps when the menu closes tells whether the row of the people was met, else the next one is tried
        n_ = 4 + (k + 1) // 2 * (1 if k % 2 else -1)
        tap('Escape'); tap('Down'); tap('Down'); tap('Right'); [tap('Down') for _ in range(n_)]; look('Graphics, row %d' % n_); tap('Right'); tap('Right'); look('just switched on'); time.sleep(5); look('five seconds later, still in the menu'); tap('Escape')
        if 'Graphics/People=2' in kept(): break
        say('not the row of the people:', kept().split()); tap('Escape'); tap('Down'); tap('Down'); tap('Right'); [tap('Down') for _ in range(n_)]; tap('Left'); tap('Left'); tap('Escape')
    time.sleep(3); look('menu closed, on'); tap('Escape'); tap('Down'); tap('Down'); tap('Right'); [tap('Down') for _ in range(n_)]
    tap('Left'); tap('Left'); time.sleep(1); look('off again: nobody'); tap('Right'); tap('Right'); time.sleep(2); look('and on again')
    tap('Escape'); time.sleep(4); look('menu closed'); key('w', 1); time.sleep(5); key('w', 0); time.sleep(1); look('five seconds of walking on'); time.sleep(1); say('kept for the next start:', kept().split()); say('PEOPLE SWITCHED ON' if 'Graphics/People=2' in kept() else 'FAILED: another row was changed, see the pictures')
    # another day by mouse, as somebody would: 25 September, 2:40 pm, clear (after each click the light is worked out anew: wait); then down past the sundial and between the great lawns
    def go(k, t, run=False): run and key('Shift_L', 1); key(k, 1); time.sleep(t); key(k, 0); run and key('Shift_L', 0); time.sleep(1)
    tap('Escape'); tap('Down'); time.sleep(1); click(629, 207); time.sleep(4); click(584, 271); time.sleep(4); click(477, 343); time.sleep(4); look('25 September set in the menu'); tap('Escape'); time.sleep(3); look('on the plaza that day'); go('s', 16, True); click(640, 360); turn(1600); look('at the sundial, looking south')
    go('d', 3.5); go('w', 12, True); look('between the lawns'); turn(700); look('the western lawn'); turn(-1400); look('the eastern lawn'); go('w', 3); look('and a little closer')
    say('the game', 'still runs' if g.poll() is None else 'ENDED with %s' % g.returncode)
finally:
    g.poll() is None and (g.send_signal(signal.SIGTERM), g.wait(20)); x.terminate(); print(''.join(l for l in open(out + '/log.txt') if 'people' in l or 'first picture' in l or 'rror' in l))
