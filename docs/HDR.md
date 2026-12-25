# Highlights brighter than white (HDR)

Key **J** (or `--hdr` at the start) switches it on and off; it is off until asked for. It needs a Mac whose screen has room above ordinary white: best on the XDR screens of the MacBook Pro, a little on other Mac screens. Everywhere else, and whenever a step fails, the ordinary picture stays and one line says why.

    ./build/morningside --hdr-info

shows a small test window for about 12 seconds and prints what the screen offers. Please paste all of it: no Mac was within reach when this was written.

## What it does

Everything is relative to *paper white*: the white of a document, as bright as the brightness slider makes it. macOS calls this extended dynamic range (EDR). A number of 1 is that white, 2 is twice its light, and the screen says how far it can go at the moment (`maximumExtendedDynamicRangeColorComponentValue`): with the slider low there is much room, with the slider at the top little. The program asks once a second and follows gently, up to 6 times paper white (`hdrSetLimit`, 1.5 to 8).

* **Unchanged:** everything up to half of paper white in light (188 of 255 in the ordinary picture), so lawns, brick, shade and faces. By day under a closed cloud deck the way out begins a little higher, at .63, and rises less. Lettering and bars are drawn as before; their white is paper white. Pictures from `--shots` are always ordinary ones.
* **Opened:** clouds, stone in low sun, the sun, lamps, lit windows, glints on wet ground. The camera's curve (shaders/post.frag) presses all of these together under white because an ordinary screen ends there. With HDR it leaves that curve at a knee, as steeply as it arrives there, and flattens towards the brightest that the screen has. No pixel becomes darker than in the ordinary picture. An overcast sky rises with three quarters of that strength (`std::max(.75f, ...)` in `Renderer::frame`): at first it was kept at white, and then the start of the game, a grey afternoon, showed no difference at all between HDR on and off.
* **Colours:** the same numbers in the same colours as before. Nothing is made more colourful than the light is; bright colours keep their hue for longer because they need not be cut off at white.

`HDRSHOT=1.3,2,6` with `--shots` renders the same frame for screens with that much room: light as `.hdr`, a map of false colours (grey below paper white, then blue 1, cyan 1.25, green 1.6, yellow 2, orange 3, red 4, white 5.5 times) and a comparison with the ordinary picture. `HDRTRY=90` throws the switch every 90 frames and resizes the window; `HDRFAKE=4` pretends such a screen on other systems, to try the code.

## How it reaches the screen

GLFW (3.3 and 3.4) always asks macOS for a window of whole numbers; it has no way to ask for floating point [1]. So src/hdr_mac.mm, about 70 lines, lays a second view over GLFW's:

1. a floating-point pixel format (`NSOpenGLPFAColorFloat`, 64 bits) and a context that shares textures with GLFW's;
2. `wantsExtendedDynamicRangeOpenGLSurface` on that view, which lets numbers above 1 through [2, 3];
3. the frame is drawn by the usual context into a 16-bit float texture, and one small pass in the second context copies it to the screen.

GLFW's own window, view and context are not touched, so taking the view away gives exactly the picture of before. Before the first frame is shown the program checks that the new surface really keeps 2.5 as 2.5 and that sixteen points of the picture arrived in it; if not, the view is removed again.

The numbers keep the window's own colours and curve, as in the ordinary picture; Apple says that an OpenGL view needs no colour space for this [2]. `HDRLINEAR=1` tries the other way: the window is declared to be extended linear Display P3 and gets light instead of encoded numbers.

## Why this way

| Way | For | Against |
|---|---|---|
| **Second OpenGL view (chosen)** | Apple shows it [2]; others report it working on Apple silicon [4, 5]; ordinary picture untouched; smallest | one copy per frame; OpenGL is deprecated since macOS 10.14, so a future macOS may drop it |
| Float format in GLFW itself | no copy | needs a changed GLFW [4], not Homebrew's; the float window would be there with HDR off too |
| CAMetalLayer fed through an IOSurface (`CGLTexImageIOSurface2D`) | the way Apple prefers [2]; full control of presenting | several times the code; Apple's header lists only the formats of macOS 10.6 and wants rectangle textures [6]; needs hand-made synchronising between OpenGL and Metal; nobody found who shows float pictures this way from OpenGL on Apple silicon. Better frame pacing is possible but unproven |

Windows and Linux: GLFW offers nothing without changes, so HDR is not made there. Browser: `drawingBufferStorage` with RGBA16F, which WebGL would need, is listed for Chromium, but when it was announced there WebKit (Safari) had given no signal, and the HDR canvas that Chrome describes is for WebGPU, not WebGL [7]. Left out.

## Certain, and not

Certain, tested on Linux with a pretend screen and a second real context: the ordinary picture is bit for bit the same with HDR off; the curve is continuous, and equal to the ordinary one below the knee; switching, resizing and refusing work without OpenGL errors; hdr_mac.mm passes the compiler's check of syntax and types against declarations copied by hand from Apple's headers (not against Apple's SDK itself).

Reported by others, not tried by us: that numbers above 1 light up through an OpenGL view on Apple silicon. [4] is a Minecraft mod whose changed GLFW does steps 1 and 2 and leaves the window's colours alone; a user with an M4 Pro on macOS 27 reports that these builds light up, and that a later build without step 2 did not. [5] does it with linear light and measured the room growing from 1.2 to about 5.8.

Only a run on the owner's Mac can show:
* that it builds with Apple's SDK, and that the screen lights up (four squares in `--hdr-info`, each brighter than the last);
* that lawn and brick do not change at all when J is pressed. If they do, try `HDRLINEAR=1` and send both outputs;
* how much room the screen gives at the owner's usual brightness, and whether it drops on battery (reported for video players [8]);
* what it costs. At full Retina size the two float pictures move about 150 MB more per frame, by estimate around one millisecond on an M5 (on an RTX A4000 at 3456 x 2160 the copy takes 0.43 ms and the camera pass is as fast as before, 0.64 ms). The frame rate in the corner tells.

## Sources

1. GLFW 3.3.8, 3.4 and master, `src/nsgl_context.m`: colour size is the sum of the bits, no float attribute. github.com/glfw/glfw
2. Apple, WWDC 2021, session 10161 "Explore HDR rendering with EDR". developer.apple.com/videos/play/wwdc2021/10161
3. Apple's headers of the macOS 11.3 SDK: NSOpenGLView.h, NSOpenGL.h, NSScreen.h
4. github.com/rrtt217/Minecraft-HDR-Mod issue 96, and the code of its GLFW at github.com/rrtt217/glfw
5. github.com/hiheyok/DeepColor, pull request 1 and `MacEdr.java`
6. Apple's CGLIOSurface.h; CAMetalLayer.h
7. caniuse on `drawingBufferStorage`, Chromium's "Intent to Implement: WebGL drawingBufferStorage", Chrome's "What's new in WebGPU 129" (all read in a search summary only)
8. github.com/mpv-player/mpv issue 18445 (read in a search summary only)
