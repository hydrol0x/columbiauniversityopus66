// A head of somebody's own: places and pictures that come while the game runs, on the corners that all heads of side A's model share (ownhead.cpp).
#pragma once
#include "core.h"
#include "ownhair.h"
struct HeadData {
    int hair = -1; HairFit fit;                      // which of gHair lies on it, -1: none
    int build = 0;                                   // whose body it stands on: PersonDraw::build
    vec3 pivot[2], skin, strand /* the hair */, brow, iris[2];        // middles of the eyes; colours, linear light
    std::vector<int16_t> move;                       // how far each corner of the finest range stands from the mean head, three numbers each, steps of .05 mm
    std::vector<uint8_t> open;                       // of each corner of the finest range: how open to the sky, how thick the flesh; none: those of the mean head
    int size = 0, fine = 0; std::vector<uint8_t> colour, own;      // RGBA pictures: colour of the skin and how much light goes through; slope across, slope along, gloss
};
