#ifndef TIDAL_AUDIO_H
#define TIDAL_AUDIO_H
#include <gb/gb.h>
#include <stdint.h>

// 0 silent, 1 title, 2..4 courses in order, 5 victory, 6 time out.
void music(uint8_t track) BANKED;
void audio_tick(void) BANKED;
enum {
    FX_SELECT = 1, FX_GO, FX_BOOST, FX_CRASH,
    FX_PICKUP, FX_PASS, FX_BEEP, FX_CHECK
};
void sfx(uint8_t id) BANKED;
#endif
