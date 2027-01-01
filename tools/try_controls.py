#!/usr/bin/env python3
"""Real key presses and mouse in the real window: what a key changes is said and taken back, the quality is changed while the picture goes on, a key gets another place. usage: NOPICS=1 python3 tools/try_controls.py OUTDIR [START COMMAND ...]   (needs Xvfb, ffmpeg, libXtst)"""
import ctypes, os, signal, subprocess, sys, time
out = os.path.abspath(sys.argv[1]); cmd = sys.argv[2:] or ['./build/morningside', '--silent', '--fresh', '--city', '-2', '--tex', '512', '--size', '1280', '720']; os.makedirs(out, exist_ok=True); D = ':79'; env = dict(os.environ, DISPLAY=D, XDG_CONFIG_HOME=out + '/settings')
x = subprocess.Popen(['Xvfb', D, '-screen', '0', '1280x720x24', '+extension', 'GLX'], stderr=subprocess.DEVNULL); time.sleep(2)
X, T = ctypes.CDLL('libX11.so.6'), ctypes.CDLL('libXtst.so.6'); X.XOpenDisplay.restype = ctypes.c_void_p; X.XStringToKeysym.restype = ctypes.c_ulong; d = ctypes.c_void_p(X.XOpenDisplay(D.encode())); t0 = time.time(); n = 0
log = open(out + '/log.txt', 'w'); g = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
def say(*a): print('%6.1f s' % (time.time() - t0), *a, flush=True)
def key(name, down): c = X.XKeysymToKeycode(d, ctypes.c_ulong(X.XStringToKeysym(name.encode()))); T.XTestFakeKeyEvent(d, c, down, 0); X.XFlush(d)
def tap(name, rest=2.5): key(name, 1); time.sleep(.3); key(name, 0); time.sleep(rest)
def click(x, y, rest=4): T.XTestFakeMotionEvent(d, -1, x, y, 0); X.XFlush(d); time.sleep(1.5); T.XTestFakeButtonEvent(d, 1, 1, 0); X.XFlush(d); time.sleep(.4); T.XTestFakeButtonEvent(d, 1, 0, 0); X.XFlush(d); time.sleep(rest)
def look(what):
    global n; subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'x11grab', '-video_size', '1280x720', '-i', D, '-frames:v', '1', '-q:v', '4', '%s/%02d.jpg' % (out, n)], env=env); say('picture %d: %s%s' % (n, what, '' if g.poll() is None else '   THE GAME HAS ENDED')); n += 1
kept = lambda: ' '.join(open(out + '/settings/morningside/settings.txt').read().split('\n')) if os.path.exists(out + '/settings/morningside/settings.txt') else '(nothing)'
try:
    while g.poll() is None and time.time() - t0 < 900 and '\nfirst picture' not in open(out + '/log.txt').read(): time.sleep(1)
    click(700, 300); time.sleep(6); look('after the start'); tap('v'); look('V: the next weather, and how to take it back'); tap('BackSpace'); look('taken back'); tap('b'); look('B: body hidden'); tap('b')
    tap('Escape', 5); click(110, 341); look('Graphics, the first guess')
    for x_, name in ((648, 'High'), (466, 'Low'), (557, 'Medium'), (648, 'High'), (375, 'Lowest'), (466, 'Low')): click(x_, 188, 6); look('Quality ' + name) if name != 'Medium' else say(name)
    click(110, 479); look('Keys'); click(740, 192); look('V clicked'); tap('w'); tap('j'); look('V is J now'); click(110, 525); look('Gamepad'); tap('Escape', 5); say('kept:', kept())
    tap('v'); look('V: HDR now'); tap('j'); look('J: weather'); tap('m', 6); look('map'); tap('m', 4); look('the end'); say('the game', 'still runs' if g.poll() is None else 'ENDED with %s' % g.returncode)
finally:
    g.poll() is None and (g.send_signal(signal.SIGTERM), g.wait(20)); x.terminate()
