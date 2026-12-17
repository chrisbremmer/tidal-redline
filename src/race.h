#ifndef RACE_H
#define RACE_H
#include <gb/gb.h>
#include <gb/cgb.h>
#include <gbdk/metasprites.h>
#include <stdint.h>
#include <string.h>
#include "audio.h"
#include "gfx.h"

typedef uint8_t u8;
typedef int8_t i8;
typedef uint16_t u16;
typedef int16_t i16;

#define FINISH 49152u
#define PILOTS 5
enum { TITLE, GUIDE, READY, RACE, PAUSED, RESULT, CUP_WIN };
enum { NONE, CHARGE, SKIM, IMPACT, SPLIT, DRAFT };
extern u8 state, course, trial, rank, fuel, throttle, turbo, stun, message, clock_left;
extern u8 pad, press, tick, count, horizon, flash, won, personal, points, choice;
extern i8 lane, curve, steer, rival_lane[PILOTS], bolt_lane;
extern u16 distance, rival[PILOTS], bolt, elapsed, best[3];
extern u8 top[20], bottom[20];
extern __at (0xcf00) u8 scroll[145];
extern u8 ghost_active, tempest, unlocked;
void unlock_cup(void);
extern u16 ghost_d;
extern i8 ghost_x;
void ghost_tick(void);
void ghost_start(void);
void reset_race(void);
void drive(void);
void open_track(void);
void video_on(u8 race);
void video_off(void);
void draw(void);
void celebrate(void);
void raster(void);
void present(void);
void text(u8 *row,u8 x,const char *s);
void number(u8 *row,u8 x,u16 value,u8 len);
void menu_screen(void) BANKED;
void panel(void) BANKED;
void bars(void) BANKED;
void save_result(void) BANKED;
void load_records(void) BANKED;
#endif
