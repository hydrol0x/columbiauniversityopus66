// Shops north of 122nd Street: names and places from the OpenStreetMap extract of the survey (contributors of OpenStreetMap, ODbL), fronts guessed, names in plain
// lettering without any emblem. {how it looks, where it stands}; included by shops.cpp
struct NorthShop { Look l; vec2 p; };
const NorthShop NORTH[] = {
    // Broadway, west side, 123rd Street to Tiemann Place
    {{"Chokolat Bakery & Tea", "CHOKOLAT", 'f', {92, 62, 46}, {84, 54, 42}, CREAM, T_GILL, .30f, "BAKERY & TEA", 'a', {96, 60, 46}, COUNTER, 6, LAMPS}, {-163, 518}},
    {{"Sovereign Associates", "SOVEREIGN ASSOCIATES", 'f', ALU, {44, 58, 88}, WHITE, T_HELV, .26f, "REAL ESTATE", 0, {}, EMPTY, 5, PAPER}, {-164, 601}},
    {{"Bahamas Deli Market", "BAHAMAS DELI MARKET", 'a', ALU, {40, 96, 132}, WHITE, T_HELV, .30f, nullptr, 'a', {36, 100, 136}, FOOD, 6, HATCH | GATE}, {-164, 611}},
    {{"Broadway Liquors", "BROADWAY LIQUORS", 'a', ALU, {136, 32, 36}, WHITE, T_HELV, .34f, nullptr, 0, {}, WINE, 6, GATE}, {-164, 641}},
    {{"La Salle Dumpling Room", "LA SALLE DUMPLING ROOM", 'g', BLACK, {44, 44, 46}, CREAM, T_GILL, .24f, nullptr, 0, {}, TABLES, 6, LAMPS}, {-163, 647}},
    {{"Bar 314", "BAR 314", 'g', BLACK, {40, 38, 40}, {226, 200, 140}, T_ROAD, .30f, nullptr, 0, {}, TABLES, 6, LAMPS | GATE}, {-165, 663}},
    {{"Cap't Loui", "CAP'T LOUI", 'f', BLACK, {30, 66, 110}, WHITE, T_GEO, .34f, nullptr, 0, {}, TABLES, 8, 0}, {-164, 676}},
    {{"Thrifty Deli Supermarket", "THRIFTY DELI SUPERMARKET", 'a', ALU, {188, 44, 38}, WHITE, T_HELV, .30f, nullptr, 'a', {184, 46, 40}, FOOD, 9, HATCH | GATE}, {-164, 688}},
    {{"El Porton", "EL PORTON", 'a', {104, 62, 40}, {150, 70, 38}, CREAM, T_SERIF, .32f, "MEXICAN RESTAURANT", 'a', {146, 60, 38}, TABLES, 5.4f, LAMPS}, {-164, 698}},
    {{"Falafel on Broadway", "FALAFEL ON BROADWAY", 'a', ALU, {60, 112, 62}, WHITE, T_HELV, .26f, nullptr, 0, {}, COUNTER, 5, GATE}, {-164, 704}},
    {{"Cafe Massawa", "MASSAWA", 'a', {92, 58, 40}, {126, 62, 40}, CREAM, T_SERIF, .32f, nullptr, 'a', {124, 58, 40}, TABLES, 6, 0}, {-165, 715}},
    {{"The Craftsman", "THE CRAFTSMAN", 'g', BLACK, {52, 44, 38}, CREAM, T_ROMAN, .28f, nullptr, 0, {}, TABLES, 7, LAMPS}, {-163, 726}},
    {{"Toast", "TOAST", 'g', {86, 52, 40}, {112, 44, 38}, CREAM, T_GEO, .36f, nullptr, 'a', {110, 42, 38}, TABLES, 8, LAMPS}, {-164, 739}},
    {{"Trufa Pizzeria", "TRUFA PIZZERIA", 'f', BLACK, {48, 50, 48}, WHITE, T_GILL, .30f, nullptr, 0, {}, TABLES, 5.4f, BOARD}, {-165, 748}},
    {{"Joe's G-H Deli", "JOE'S DELI", 'a', ALU, {44, 92, 60}, WHITE, T_HELV, .32f, "COFFEE   SANDWICHES   GROCERY", 'a', {42, 96, 62}, FOOD, 5, HATCH}, {-165, 755}},
    {{"Peking Garden", "PEKING GARDEN", 'a', ALU, {160, 36, 34}, {244, 220, 130}, T_HELV, .30f, "CHINESE RESTAURANT", 0, {}, COUNTER, 5, GATE}, {-164, 759}},
    {{"Oasis Jimma Juice Bar", "OASIS JUICE BAR", 'a', ALU, {84, 128, 62}, WHITE, T_GILL, .28f, nullptr, 0, {}, COUNTER, 5, 0}, {-164, 766}},
    {{"Starbucks", "STARBUCKS COFFEE", 'f', BLACK, {28, 84, 62}, WHITE, T_GEO, .28f, nullptr, 0, {}, COUNTER, 8, 0}, {-163, 776}},
    // Broadway at 125th Street
    {{"Claremont Pharmacy", "CLAREMONT PHARMACY", 'a', ALU, {40, 84, 146}, WHITE, T_HELV, .32f, nullptr, 0, {}, PHARMACY, 7, GATE}, {-165, 814}},
    {{"Jin Ramen", "JIN RAMEN", 'g', BLACK, {54, 40, 36}, CREAM, T_GILL, .30f, nullptr, 0, {}, TABLES, 7, LAMPS}, {-164, 819}},
    {{"Chase", "CHASE", 'f', ALU, {44, 88, 156}, WHITE, T_HELV, .40f, nullptr, 0, {}, BANK, 12, 0}, {-113, 878}},
    // 125th Street, south side, from Broadway eastwards
    {{"Columbia Deli & Cafe", "COLUMBIA DELI & CAFE", 'a', ALU, {52, 84, 128}, WHITE, T_HELV, .28f, nullptr, 'a', {50, 86, 132}, FOOD, 6, HATCH}, {-117, 836}},
    {{"Bank of America", "BANK OF AMERICA", 'f', ALU, {232, 232, 234}, {36, 52, 110}, T_HELV, .32f, nullptr, 0, {}, BANK, 9, 0}, {-113, 835}},
    {{"Subway", "SUBWAY", 'f', ALU, {40, 96, 58}, {244, 214, 80}, T_HELV, .36f, nullptr, 0, {}, COUNTER, 6, 0}, {-105, 831}},
    {{"Island Grill", "ISLAND GRILL", 'a', ALU, {226, 178, 60}, {40, 74, 46}, T_HELV, .32f, nullptr, 0, {}, COUNTER, 6, GATE}, {-99, 828}},
    {{"Duane Reade", "DUANE READE", 'f', ALU, {236, 236, 236}, {30, 52, 110}, T_HELV, .40f, "PHARMACY", 0, {}, PHARMACY, 11, 0}, {-89, 823}},
    {{"Lala Wine & Liquor", "WINE & LIQUOR", 'a', ALU, {116, 34, 48}, WHITE, T_SERIF, .32f, "LALA", 0, {}, WINE, 7, GATE}, {-81, 819}},
    {{"C-Town", "C-TOWN SUPERMARKET", 'f', ALU, {204, 44, 40}, WHITE, T_HELV, .46f, nullptr, 0, {}, FOOD, 17, PAPER}, {-46, 795}},
};
