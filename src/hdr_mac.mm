// macOS: light above paper white in an OpenGL window. A clear-to-events view with a floating-point context of its own is laid over GLFW's view; GLFW's window, view and context stay as they are, and taking the view away
// brings the ordinary picture back. Sources and what is certain: docs/HDR.md. Everything here runs on the main thread, as GLFW wants it.
#define GL_SILENCE_DEPRECATION
#pragma clang diagnostic ignored "-Wdeprecated-declarations"      // all of OpenGL, since 2018
#import <Cocoa/Cocoa.h>
#include <unistd.h>
#include "hdr.h"
#define GLFW_INCLUDE_NONE
#define GLFW_EXPOSE_NATIVE_COCOA
#define GLFW_EXPOSE_NATIVE_NSGL
#include <GLFW/glfw3.h>
#include <GLFW/glfw3native.h>
@interface MorningsideHdrView : NSView
@end
@implementation MorningsideHdrView
- (NSView*)hitTest:(NSPoint)point { (void)point; return nil; }      // the mouse belongs to GLFW's view below
- (BOOL)isOpaque { return YES; }
- (BOOL)acceptsFirstResponder { return NO; }
@end
static MorningsideHdrView* gView = nil; static NSOpenGLContext* gCtx = nil; static bool gSpace = false; static int gW = 0, gH = 0, gNew = 0; static GLint gSync = -1;
static std::string text(NSString* s) { return s ? std::string([s UTF8String]) : std::string("?"); }
static NSScreen* screenOf(NSWindow* w) { NSScreen* s = w ? [w screen] : nil; return s ? s : [NSScreen mainScreen]; }
static HdrScreen look(NSScreen* s) {
    HdrScreen r; if (!s) return r;
    if (@available(macOS 10.15, *)) { r.name = text([s localizedName]); r.now = [s maximumExtendedDynamicRangeColorComponentValue]; r.most = [s maximumPotentialExtendedDynamicRangeColorComponentValue]; r.reference = [s maximumReferenceExtendedDynamicRangeColorComponentValue]; } r.space = text([[s colorSpace] localizedName]); return r;
}
static NSOpenGLPixelFormat* format(int k) {      // as Apple shows it first; then with alpha named, as GLFW's and SDL's HDR builds ask for it
    const NSOpenGLPixelFormatAttribute a[] = {NSOpenGLPFAAccelerated, NSOpenGLPFADoubleBuffer, NSOpenGLPFAOpenGLProfile, NSOpenGLProfileVersion4_1Core, NSOpenGLPFAColorFloat, NSOpenGLPFAColorSize, NSOpenGLPixelFormatAttribute(k == 2 ? 48 : 64), NSOpenGLPixelFormatAttribute(k ? NSOpenGLPFAAlphaSize : 0), 16, 0};
    return [[NSOpenGLPixelFormat alloc] initWithAttributes:a];
}
namespace hdrsys {
HdrScreen screen(GLFWwindow* w) { @autoreleasepool { return look(screenOf(glfwGetCocoaWindow(w))); } }
bool open(GLFWwindow* w, bool linear, std::string& why) { @autoreleasepool {
    NSWindow* win = glfwGetCocoaWindow(w); NSOpenGLContext* own = glfwGetNSGLContext(w); NSView* under = [win contentView]; if (!win || !own || !under) { why = "no Cocoa window"; return false; } if (gView) return true;
    if (![NSView instancesRespondToSelector:@selector(setWantsExtendedDynamicRangeOpenGLSurface:)]) { why = "this macOS has no HDR for OpenGL any more"; return false; }
    NSOpenGLPixelFormat* f = nil; for (int k = 0; k < 3 && !f; k++) f = format(k); if (!f) { why = "macOS gives no floating-point window"; return false; }
    gCtx = [[NSOpenGLContext alloc] initWithFormat:f shareContext:own]; [f release]; if (!gCtx) { why = "macOS gives no second context"; return false; }
    if (linear) if (CGColorSpaceRef c = CGColorSpaceCreateWithName(kCGColorSpaceExtendedLinearDisplayP3)) { if (NSColorSpace* n = [[NSColorSpace alloc] initWithCGColorSpace:c]) { [win setColorSpace:n]; [n release]; gSpace = true; } CGColorSpaceRelease(c); }
    gView = [[MorningsideHdrView alloc] initWithFrame:[under bounds]]; [gView setAutoresizingMask:NSViewWidthSizable | NSViewHeightSizable]; [gView setWantsBestResolutionOpenGLSurface:[under wantsBestResolutionOpenGLSurface]]; [gView setWantsExtendedDynamicRangeOpenGLSurface:YES];
    [under addSubview:gView]; [gCtx setView:gView]; gSync = -1; gW = gH = 0; gNew = 5; [own makeCurrentContext]; return true;
} }
void close(GLFWwindow* w) { @autoreleasepool {
    NSOpenGLContext* own = glfwGetNSGLContext(w); [own makeCurrentContext]; if (gCtx) { [gCtx clearDrawable]; [gCtx release]; gCtx = nil; } if (gView) { [gView removeFromSuperview]; [gView release]; gView = nil; }
    if (gSpace) { [(NSWindow*)glfwGetCocoaWindow(w) setColorSpace:nil]; gSpace = false; } [own update];
} }
bool enter(GLFWwindow* w, int W, int H) { @autoreleasepool { if (!gCtx || !gView) return false; GLint sync = 1; [(NSOpenGLContext*)glfwGetNSGLContext(w) getValues:&sync forParameter:NSOpenGLContextParameterSwapInterval]; if (sync != gSync) { [gCtx setValues:&sync forParameter:NSOpenGLContextParameterSwapInterval]; gSync = sync; }      /* waits for the screen when the window's own context is told to */
    if (W != gW || H != gH || gNew > 0) { [gCtx update]; gW = W; gH = H; if (gNew > 0) gNew--; }      /* a fresh view may get its surface only after the first frames */ [gCtx makeCurrentContext]; return [NSOpenGLContext currentContext] == gCtx; } }
void leave(GLFWwindow* w, bool show) { @autoreleasepool {
    if (show && gCtx) { [gCtx flushBuffer]; if (!([(NSWindow*)glfwGetCocoaWindow(w) occlusionState] & NSWindowOcclusionStateVisible)) usleep(16000); }      // nothing waits for the screen while the window is hidden
    [(NSOpenGLContext*)glfwGetNSGLContext(w) makeCurrentContext];
} }
std::string describe(GLFWwindow* w) { @autoreleasepool {
    std::string r = "macOS " + text([[NSProcessInfo processInfo] operatingSystemVersionString]); char b[256];
    for (NSScreen* s in [NSScreen screens]) { const HdrScreen h = look(s); const NSSize z = [s frame].size; long hz = 0; if (@available(macOS 12.0, *)) hz = long([s maximumFramesPerSecond]); snprintf(b, sizeof b, "\nscreen %s: %.0f x %.0f points at %.1f, %ld Hz, colours \"%s\"; room for highlights now %.2f, at most %.2f, reference %.2f", h.name.c_str(), z.width, z.height, double([s backingScaleFactor]), hz, h.space.c_str(), h.now, h.most, h.reference); r += b; }
    // what the window makes of our numbers: half grey, red and green, as light in Display P3; the plain sRGB curve gives 0.214, and red stays (1 0 0) on a P3 screen
    NSColorSpace* from = [(NSWindow*)glfwGetCocoaWindow(w) colorSpace]; if (!from) from = [screenOf(glfwGetCocoaWindow(w)) colorSpace]; CGColorSpaceRef c = CGColorSpaceCreateWithName(kCGColorSpaceExtendedLinearDisplayP3); NSColorSpace* to = c ? [[[NSColorSpace alloc] initWithCGColorSpace:c] autorelease] : nil; if (c) CGColorSpaceRelease(c);
    if (from && to && [from numberOfColorComponents] == 3) for (int k = 0; k < 3; k++) { const CGFloat in[4] = {k == 0 ? .5 : k == 1 ? 1. : 0., k == 0 ? .5 : k == 2 ? 1. : 0., k == 0 ? .5 : 0., 1}; NSColor* q = [[NSColor colorWithColorSpace:from components:in count:4] colorUsingColorSpace:to]; CGFloat o[4] = {0, 0, 0, 0}; if (q && [q numberOfComponents] == 4) [q getComponents:o]; snprintf(b, sizeof b, "%s%s %.3f %.3f %.3f", k ? ", " : "\nour numbers as light: ", k == 0 ? "half grey" : k == 1 ? "red" : "green", double(o[0]), double(o[1]), double(o[2])); r += b; }
    NSOpenGLPixelFormat* f = nil; int k = 0; for (; k < 3 && !f; k++) f = format(k); if (f) { GLint v[3] = {0, 0, 0}; [f getValues:&v[0] forAttribute:NSOpenGLPFAColorFloat forVirtualScreen:0]; [f getValues:&v[1] forAttribute:NSOpenGLPFAColorSize forVirtualScreen:0]; [f getValues:&v[2] forAttribute:NSOpenGLPFAAlphaSize forVirtualScreen:0]; snprintf(b, sizeof b, "\nfloating-point window: format %d, float %d, %d bits, alpha %d", k, int(v[0]), int(v[1]), int(v[2])); r += b; [f release]; } else r += "\nfloating-point window: none"; return r;
} }
}
