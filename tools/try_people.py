#!/usr/bin/env python3
"""Plays the real game with real key presses on a screen of its own: starts it without options, opens the menu with Esc, sets Graphics > People to "As filmed", closes it and walks a little.
usage: try_people.py OUTDIR [START COMMAND ...]      (needs Xvfb, ffmpeg and libXtst; the command defaults to ./build/morningside --silent). The pictures 0..n show what a player sees; the settings go to OUTDIR, not to the player's own."""
import ctypes, os, signal, subprocess, sys, time
out = os.path.abspath(sys.argv[1]); cmd = sys.argv[2:] or ['./build/morningside', '--silent']; os.makedirs(out, exist_ok=True); D = ':77'; env = dict(os.environ, DISPLAY=D, XDG_CONFIG_HOME=out + '/settings')
x = subprocess.Popen(['Xvfb', D, '-screen', '0', '1280x720x24', '+extension', 'GLX'], stderr=subprocess.DEVNULL); time.sleep(2)
X, T = ctypes.CDLL('libX11.so.6'), ctypes.CDLL('libXtst.so.6'); X.XOpenDisplay.restype = ctypes.c_void_p; X.XStringToKeysym.restype = ctypes.c_ulong; d = ctypes.c_void_p(X.XOpenDisplay(D.encode())); t0 = time.time(); n = 0
log = open(out + '/log.txt', 'w'); g = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
def say(*a): print('%6.1f s' % (time.time() - t0), *a, flush=True)
def key(name, down): c = X.XKeysymToKeycode(d, ctypes.c_ulong(X.XStringToKeysym(name.encode()))); T.XTestFakeKeyEvent(d, c, down, 0); X.XFlush(d)
def tap(name): key(name, 1); time.sleep(.12); key(name, 0); time.sleep(.9)      # short: from .35 s on the menu takes it for a held key and goes on by itself
def look(what):
    global n; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'x11grab', '-video_size', '1280x720', '-i', D, '-frames:v', '1', '-q:v', '3', '%s/%d.jpg' % (out, n)], env=env); say('picture %d: %s' % (n, what)); n += 1
try:
    while g.poll() is None and time.time() - t0 < 900 and 'first picture' not in open(out + '/log.txt').read(): time.sleep(1)
    T.XTestFakeMotionEvent(d, -1, 640, 360, 0); X.XFlush(d); time.sleep(8); look('after the start, People off')
    tap('Escape'); look('menu'); tap('Down'); tap('Down'); tap('Right'); [tap('Down') for _ in range(4)]; look('Graphics, on People'); say('switched on'); tap('Right'); tap('Right'); look('just switched on'); time.sleep(5); look('five seconds later, still in the menu')
    tap('Escape'); time.sleep(4); look('menu closed'); key('w', 1); time.sleep(5); key('w', 0); time.sleep(1); look('five seconds of walking on'); time.sleep(1); f = [os.path.join(a, b) for a, _, c in os.walk(out + '/settings') for b in c]; kept = ''.join(open(q).read() for q in f); say('kept for the next start:', kept.split()); say('PEOPLE SWITCHED ON' if 'Graphics/People=2' in kept else 'FAILED: another row was changed, see the pictures')
    say('the game', 'still runs' if g.poll() is None else 'ENDED with %s' % g.returncode)
finally:
    g.poll() is None and (g.send_signal(signal.SIGTERM), g.wait(20)); x.terminate(); print(''.join(l for l in open(out + '/log.txt') if 'people' in l or 'first picture' in l or 'rror' in l))
