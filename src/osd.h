// What the flight controller writes into the picture of the drone before it is sent: a page of characters, 12 by 18 dots each, white with a black edge, as the usual chip draws it. 30 by 13 of them on an analog link, 53 by 20 on a digital one.
// Dots: 0 nothing, 128 black, 255 white. shaders/goggles.frag lays the page into the picture, so that a weak radio damages it like all the rest.
#pragma once
#include <cstdint>
#include <string>
#include <vector>
namespace osd {
struct Page {
    int cols = 30, rows = 13, w = 360, h = 234; std::vector<uint8_t> px; int stamp = 0;
    void open(int c, int r);                                    // an empty page
    void dot(int x, int y); void edge();                        // white dots; edge(): everything gets its black edge, at the end
    void put(int col, int row, const std::string& s);          // big characters; what the font lacks stays empty
    void small(int col, int row, const char* s, int dy = 0);  // a unit in one cell: up to three tiny letters below each other
    void line(int x0, int y0, int x1, int y1);
    void battery(int col, int row, float full); void bars(int col, int row); void house(int col, int row); void lever(int col, int row); void arrow(int col, int row, float a /* 0 up, turning right */); void cross(int col, int row);
    void horizon(float pitch, float roll, float lens); void compass(int col, int row, int n, float yaw); void ladders(int col);
};
}
