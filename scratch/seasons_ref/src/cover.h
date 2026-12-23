// Ground cover grown leaf by leaf (cover.cpp, shaders/cover.*): which plant fills which bed.
#pragma once
struct World;
enum CoverKind { CV_NONE = -1, CV_PACHYSANDRA, CV_IVY, CV_VINCA, CV_LOW /* pachysandra that stays a hand high */, CV_KINDS };
int coverKind(float x, float y);      // the plant that fills the bed ("ivy" in the layout) at a place; CV_NONE: the bed keeps its old look
bool bareBed(float x, float y);      // beds the layout calls ivy where the film shows only soil and dead leaves
