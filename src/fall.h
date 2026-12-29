// The weather that one feels: rain, snow, wind, wet ground, lying snow, lightning. See src/fall.cpp. (The sky that belongs to it is made by src/daylight.cpp; src/weather.cpp is about something else, the dirt that years of rain leave on walls.)
#pragma once
#include "moment.h"
struct Renderer; struct Camera; struct FrameData;
void fallChoose(const Moment& m, bool snap);      // the weather has been chosen; snap: for stills, at once and as after an hour of it
void fallBefore(double utc);      // the shared course: the ground at that time, after the weathers that went before
void fallStep(Renderer& R, float dt);              // once a frame, before anything is drawn
void fallNumbers(FrameData& F, bool still);        // RAIN, SNOW, SWAY .. of frame.glsl
float windAsked(); void askWind(float mps);        // m/s without gusts; -1: as the weather has it
bool weatherRuns(); void letWeatherRun(bool on);   // changes by itself
bool cloudsDrift(); void letCloudsDrift(bool on);   // small clouds sail on while the clock stands (daylight.cpp)
bool lightningOn(); void lightning(bool on);        // the flashes, for those who cannot bear them
std::string windWords(float mps);
