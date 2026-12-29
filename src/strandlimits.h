#pragma once
// What the bytes of grown hair may hold (docs/OWNHEADS.md, "Strands"). One place for both sides: the maker (tools/ownhead/src/grow.cpp) keeps to it, the reader (src/headgrow.cpp) refuses what is more, and a refused head is shown to nobody.
namespace strands { enum { GUIDES = 4000, POINTS = 40000, OF_ONE = 64 /* points of one guide */, LEAST = 2 }; }
