"""Lines at the head of Riverside Drive, shared by cook_north_z.py and cook_north.py: retaining walls of the city's survey, carried on along the walks as the street photographs of 2024 show them."""
from shapely.geometry import Polygon, LineString, box
WEST = [(-427.6, 848.2), (-427.9, 847.6), (-428.6, 847.1), (-433.8, 844.5), (-438.6, 840.2), (-442.5, 834.4), (-444.7, 828.1), (-445.4, 820.0), (-444.6, 812.0)]
EAST = [(-402.66, 848.2), (-402.1, 847.6), (-397.8, 847.2), (-394.8, 845.7), (-391.4, 843.1), (-387.5, 838.4), (-385.7, 835.3), (-384.2, 830.6)]
SOUTH = [(-378.0, 817.6), (-376.9, 812.0), (-375.3, 808.0), (-370.6, 801.8)]      # beyond the walk that goes down to the park
DECK = box(-428.6, 846, -401.4, 990)
PLATEAU = Polygon([(-427.6, 857.2), *WEST, *SOUTH[::-1], *EAST[::-1], (-402.66, 857.2)])      # a little beyond the end of the ground, so that its last edge is still up
WALLS = [LineString(l) for l in (WEST[1:], EAST[1:], SOUTH)]
HEX = Polygon([(-404.6, 850), (-397.6, 850), *EAST[1:], *SOUTH, (-364.5, 799), (-359.6, 791), (-354, 782), (-358, 784), (-380, 784), (-406, 830)])      # paved with hexagonal blocks up to the kerb
