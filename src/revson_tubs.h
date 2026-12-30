// The black tubs round the sunken court and on the terrace between International Affairs and East Campus, as the autumn film (2024 or before) has them (848 to 856, 886 to 912, 942 to 954).
// On the open terrace they stand in rows nine metres apart; places from the feet of the tubs, good to about .3 m. Used by area_revsoncourt.cpp (the tubs, the bare twigs) and flora_plaza.cpp (what grows there in the warm half).
#pragma once
struct RevsonTub { float x, y, deg; bool purple; float h, r; bool ivy; };      // deg: turn of the long side from the x axis; h, r: height and half width of what grows in it
inline constexpr RevsonTub REVSON_TUBS[] = {
    {179.10f, 10.8f, 90, false, 2.0f, .62f, false}, {179.12f, -2.35f, -64, true, 1.85f, .95f, false}, {200.92f, -2.9f, 0, true, 1.75f, .80f, true}, {201.3f, 10.6f, 0, false, 2.0f, .85f, false},      // at the corners of the court's rail
    {207.45f, 15.2f, 0, true, 1.65f, .85f, true}, {207.5f, 7.8f, 0, false, 2.35f, 1.15f, false}, {207.45f, .05f, 0, false, 2.2f, 1.05f, false}, {207.5f, -7.5f, 0, true, 1.75f, .92f, false},
    {216.6f, 7.7f, 0, false, 1.75f, .75f, true}, {216.1f, -.35f, 0, false, 2.30f, 1.18f, false}, {216.0f, -7.1f, 0, true, 1.60f, .95f, true},
    {228.7f, 7.6f, 0, false, 1.55f, .62f, false}, {228.5f, -.6f, 0, true, 1.55f, .80f, true}, {228.0f, -8.0f, 0, true, 1.60f, .90f, true}};
