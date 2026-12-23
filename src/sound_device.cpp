// The two vendored sound libraries: miniaudio (the way to the loudspeakers on macOS, Linux, Windows and the web, found at run time, so nothing needs to be installed) and stb_vorbis (reads .ogg).
#include "sound_mixer.h"
#define MA_NO_DECODING
#define MA_NO_ENCODING
#define MA_NO_ENGINE
#define MA_NO_NODE_GRAPH
#define MA_NO_RESOURCE_MANAGER
#define MA_NO_GENERATION
#define MINIAUDIO_IMPLEMENTATION
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wall"
#pragma GCC diagnostic ignored "-Wextra"
#endif
#include "miniaudio.h"
static ma_device gDev; static ma_context gCtx; static bool gOpen = false;
static void feed(ma_device*, void* out, const void*, ma_uint32 n) { mixer().process(static_cast<float*>(out), int(n)); }
#ifdef __linux__
#include <dlfcn.h>
static void hush(const char*, int, const char*, int, const char*, ...) {}      // ALSA tells the terminal at length that a machine has no sound card
#endif
bool deviceOpen() {      // may take a moment (a sound server has to answer): called away from the frame. False: no loudspeaker, and the walk goes on in silence
#if defined(__linux__) && !defined(__EMSCRIPTEN__)
    if (void* l = dlopen("libasound.so.2", RTLD_NOW)) if (void* f = dlsym(l, "snd_lib_error_set_handler")) reinterpret_cast<int (*)(void (*)(const char*, int, const char*, int, const char*, ...))>(f)(hush);
#endif
    ma_context_config cc = ma_context_config_init(); cc.threadPriority = ma_thread_priority_high;
    ma_backend order[] = {ma_backend_coreaudio, ma_backend_wasapi, ma_backend_pulseaudio, ma_backend_alsa, ma_backend_jack, ma_backend_sndio, ma_backend_audio4, ma_backend_oss, ma_backend_aaudio, ma_backend_webaudio};      // without miniaudio's last resort, a device that swallows everything
    if (ma_context_init(order, sizeof(order) / sizeof(order[0]), &cc, &gCtx) != MA_SUCCESS) return false;
    ma_device_config c = ma_device_config_init(ma_device_type_playback); c.playback.format = ma_format_f32; c.playback.channels = 2; c.sampleRate = Mixer::FS; c.dataCallback = feed; c.noPreSilencedOutputBuffer = MA_TRUE;
#ifdef __EMSCRIPTEN__
    c.periodSizeInFrames = 2048;      // the page's one thread also draws
#else
    c.periodSizeInMilliseconds = 10; c.periods = 3;
#endif
    if (ma_device_init(&gCtx, &c, &gDev) != MA_SUCCESS) { ma_context_uninit(&gCtx); return false; }
    if (ma_device_start(&gDev) != MA_SUCCESS) { ma_device_uninit(&gDev); ma_context_uninit(&gCtx); return false; }
    return gOpen = true;
}
void deviceClose() { if (gOpen) { ma_device_uninit(&gDev); ma_context_uninit(&gCtx); gOpen = false; } }
#include "stb_vorbis.c"
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif
