// Parts that signs are built of: bars and plates with rounded edges, cap screws, foot plates. x along the sign, y towards the back, z up, like every wall seen from outside.
#pragma once
#include "print.h"
// a box whose edges are eased by r: flat faces, bevels shaded round. 44 triangles; lod 1 and further: the plain box. skip as in MeshBuilder::box
void rbox(MeshBuilder& b, vec3 lo, vec3 hi, float r, Mat m, int lod = 0, int skip = 0);
void rplate(MeshBuilder& b, float x0, float x1, float z0, float z1, float y0, float y1, float r, Mat m, int lod = 0);      // sheet with round corners, front at y0 and back at y1, both faces and the edge
void screw(MeshBuilder& b, float x, float y, float z, float r, Tint t, int lod = 0, float out = .0025f);                    // button head on a front face
void foot(MeshBuilder& b, float x, float w, float d, int lod);                                                              // welded base plate with four nuts, on the ground
void legs(MeshBuilder& b, float hw, float H, float wx, float dy, int lod);                                                  // the two posts of the campus boards
void lattice(MeshBuilder& b, float hw, float zp, float dy, int lod);                                                        // crosses of flat bar under the panel, in tiers of .4 m
