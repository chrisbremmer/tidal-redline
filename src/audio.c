#pragma bank 4
#include "audio.h"

// A bar has 16 sixteenths. A dot in the score (R) lets the lead ring out.
// The same divider sounds one octave lower on the wavetable channel.
enum {
    R,
    C3, Cs3, D3, Eb3, E3, F3, Fs3, G3, Ab3, A3, Bb3, B3,
    C4, Cs4, D4, Eb4, E4, F4, Fs4, G4, Ab4, A4, Bb4, B4,
    C5, Cs5, D5, Eb5, E5, F5, Fs5, G5, Ab5, A5, Bb5, B5,
    C6, Cs6, D6, Eb6, E6, F6, Fs6, G6, Ab6, A6, Bb6, B6
};

static const uint16_t pitch[] = {
    0,
    44, 157, 263, 363, 457, 547, 631, 711, 786, 856, 923, 986,
    1046, 1102, 1155, 1205, 1253, 1297, 1339, 1379, 1417, 1452, 1486, 1517,
    1547, 1575, 1602, 1627, 1650, 1673, 1694, 1714, 1732, 1750, 1767, 1783,
    1798, 1812, 1825, 1837, 1849, 1860, 1871, 1881, 1890, 1899, 1907, 1915
};

// A rounded saw with a second harmonic for small speakers.
static const uint8_t wave[] = {
    0x8b,0xde,0xff,0xed,0xbc,0xba,0x99,0x99,
    0x88,0x76,0x54,0x33,0x21,0x01,0x23,0x56
};

enum {
    Am, FM, CM, GM, Dm, BbM, Gm, A7, Em, DM, Bm, B7,
    Cm, AbM, EbM, Fm, G7, Fs7, E7
};
typedef struct {
    uint8_t root, fifth, harp[4];
} harmony_t;
static const harmony_t keys[] = {
    {A3, E4, {C4,E4,G4,A4}},
    {F3, C4, {C4,E4,F4,A4}},
    {C3, G3, {C4,E4,G4,D5}},
    {G3, D4, {B3,D4,G4,A4}},
    {D3, A3, {D4,F4,A4,C5}},
    {Bb3,F4, {Bb3,D4,F4,A4}},
    {G3, D4, {Bb3,D4,F4,G4}},
    {A3, E4, {Cs4,E4,G4,A4}},
    {E3, B3, {B3,E4,G4,B4}},
    {D3, A3, {D4,Fs4,A4,B4}},
    {B3, Fs4,{D4,Fs4,A4,B4}},
    {B3, Fs4,{Eb4,Fs4,A4,B4}},
    {C3, G3, {C4,Eb4,G4,Bb4}},
    {Ab3,Eb4,{C4,Eb4,G4,Ab4}},
    {Eb3,Bb3,{Bb3,Eb4,G4,C5}},
    {F3, C4, {C4,Eb4,F4,Ab4}},
    {G3, D4, {B3,D4,F4,G4}},
    {Fs3,Cs4,{Cs4,E4,Fs4,Bb4}},
    {E3, B3, {B3,D4,E4,Ab4}}
};

// Each groove row drives bass (1 root, 2 fifth, 3 octave), pulse
// (chord degrees 1..4 or 5 for a pitched kick), then noise percussion.
// Percussion 1 closed hat, 2 open hat, 3 clap, 4 snare, 5 kick attack.
enum { INTRO, DRIVE, SWING, TURBO, BREAK, FILL, END };
static const uint8_t grooves[][3][16] = {
    {
        {1,0,0,1,0,0,3,0,1,0,0,2,0,0,1,0},
        {5,0,1,0,2,0,3,0,5,0,4,0,2,0,3,0},
        {5,0,1,0,3,0,1,0,5,0,2,0,3,0,1,0}
    },{
        {1,0,3,1,0,2,1,0,1,0,3,1,0,2,1,0},
        {5,0,2,3,5,0,4,0,5,1,2,3,5,0,4,0},
        {5,0,2,0,4,0,1,1,5,0,2,0,4,0,1,0}
    },{
        {1,0,0,3,0,1,0,2,1,0,0,3,0,1,2,0},
        {5,1,2,0,3,0,4,0,5,1,2,3,0,4,3,0},
        {5,0,1,0,3,0,2,0,5,0,1,1,3,0,2,0}
    },{
        {1,1,3,0,1,0,3,2,1,1,3,0,1,0,2,3},
        {5,2,1,2,5,2,3,4,5,2,1,2,5,2,4,3},
        {5,0,2,0,4,1,1,0,5,0,2,1,4,0,1,1}
    },{
        {1,0,0,0,0,0,0,0,1,0,0,0,0,0,2,0},
        {1,0,2,0,3,0,4,0,2,0,3,0,4,0,2,0},
        {0,0,0,0,0,0,1,0,3,0,0,0,0,0,1,0}
    },{
        {1,0,3,1,0,2,1,0,1,0,3,0,2,0,1,0},
        {5,1,2,0,5,3,4,0,5,4,3,0,2,0,1,2},
        {5,0,2,0,4,0,1,0,4,0,3,3,4,4,3,4}
    },{
        {1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0},
        {1,0,2,0,3,0,4,0,0,0,0,0,0,0,0,0},
        {2,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0}
    }
};

typedef struct {
    uint8_t chord, groove, lead[16];
} bar_t;


// "Coast Is Clear" · A minor, delayed fourth on the opening hook.
static const bar_t coast[] = {
    {Am, BREAK, {R,R,R,R,E5,R,C5,R,A4,R,R,R,R,R,B4,C5}},
    {FM, BREAK, {E5,R,R,R,R,D5,C5,R,A4,R,R,R,G4,R,A4,R}},
    {CM, INTRO, {G4,R,R,R,E4,R,G4,R,C5,R,D5,R,E5,R,R,R}},
    {GM, FILL, {D5,R,R,R,R,R,B4,R,G4,R,R,R,R,R,E4,G4}},
    {Am, INTRO, {A4,R,R,C5,R,R,E5,R,R,A5,R,G5,R,R,E5,R}},
    {FM, INTRO, {C5,R,R,A4,R,G4,A4,R,C5,R,R,R,R,D5,E5,R}},
    {CM, INTRO, {G5,R,R,R,E5,R,R,R,D5,R,E5,R,C5,R,G4,R}},
    {E7, FILL, {B4,R,R,R,Ab4,R,B4,R,E5,R,R,R,R,R,R,R}},
};

// "Red Sky Relay" · D minor, alternating calls and clipped replies.
static const bar_t relay[] = {
    {Dm, DRIVE, {D5,R,R,F5,R,R,A5,R,R,G5,R,F5,R,E5,D5,R}},
    {BbM, DRIVE, {R,R,F4,A4,R,D5,R,R,C5,R,R,R,A4,R,G4,R}},
    {FM, DRIVE, {A4,R,R,C5,R,R,F5,R,R,E5,R,C5,R,D5,C5,R}},
    {CM, DRIVE, {R,R,G4,C5,R,D5,R,R,E5,R,R,R,R,C5,D5,E5}},
    {Dm, DRIVE, {F5,R,R,E5,R,R,D5,R,A4,R,R,D5,R,E5,F5,R}},
    {BbM, DRIVE, {D5,R,R,R,R,R,F5,R,R,A5,R,F5,R,D5,C5,R}},
    {Gm, DRIVE, {Bb4,R,R,D5,R,R,G5,R,F5,R,D5,R,Bb4,R,G4,R}},
    {A7, FILL, {A4,R,R,R,E5,R,Cs5,R,A4,R,R,R,R,R,C5,Cs5}},
    {BbM, BREAK, {D5,R,R,R,R,R,R,R,R,R,A4,R,D5,R,F5,R}},
    {CM, SWING, {E5,R,R,R,R,R,R,R,R,G5,R,E5,R,D5,C5,R}},
    {Dm, SWING, {A4,R,R,R,R,D5,R,F5,R,R,D5,R,C5,R,A4,R}},
    {FM, SWING, {C5,R,R,R,R,R,A4,R,R,F4,R,G4,R,A4,C5,R}},
    {Gm, SWING, {D5,R,R,Bb4,R,R,G4,R,R,R,G5,R,R,R,F5,R}},
    {Am, SWING, {E5,R,R,C5,R,R,A4,R,R,R,A5,R,R,R,G5,R}},
    {BbM, DRIVE, {F5,R,R,R,D5,R,R,R,Bb4,R,R,R,D5,R,F5,R}},
    {A7, FILL, {E5,R,E5,R,E5,R,R,R,Cs5,R,R,R,R,A4,Cs5,R}},
};

// "Blueglass" · rolling syncopations under a rising major-sixth figure.
static const bar_t blue[] = {
    {GM, SWING, {B4,R,D5,R,R,R,G5,R,R,R,Fs5,G5,R,R,D5,R}},
    {DM, SWING, {A4,R,D5,R,R,Fs5,R,R,E5,R,D5,R,R,R,A4,R}},
    {Em, SWING, {B4,R,E5,R,R,R,G5,R,R,R,Fs5,G5,R,R,B5,R}},
    {CM, SWING, {G5,R,R,R,E5,R,D5,R,R,E5,R,C5,R,R,G4,A4}},
    {GM, SWING, {B4,R,R,R,R,G4,B4,R,D5,R,R,G5,R,R,D5,R}},
    {Bm, SWING, {Fs5,R,R,R,R,D5,B4,R,A4,R,R,R,B4,R,D5,R}},
    {CM, SWING, {E5,R,G5,R,R,E5,R,D5,R,C5,R,R,R,G4,A4,B4}},
    {DM, FILL, {A4,R,R,R,R,Fs4,A4,R,D5,R,R,R,R,R,R,R}},
    {Em, BREAK, {G4,R,B4,R,E5,R,R,R,R,R,R,B4,R,R,E5,R}},
    {CM, SWING, {C5,R,R,R,R,R,D5,R,E5,R,R,R,R,R,G5,R}},
    {GM, SWING, {B5,R,R,R,A5,R,G5,R,R,R,B4,R,D5,R,G5,R}},
    {DM, SWING, {A5,R,R,R,G5,R,Fs5,R,R,R,D5,R,R,R,A4,R}},
    {Em, DRIVE, {G4,R,B4,R,E5,R,R,R,R,B5,R,G5,R,E5,B4,R}},
    {Bm, DRIVE, {Fs4,R,B4,R,D5,R,R,R,R,A5,R,Fs5,R,D5,B4,R}},
    {CM, DRIVE, {G4,R,C5,R,E5,R,R,R,R,G5,R,E5,R,C5,G4,R}},
    {DM, FILL, {A4,R,D5,R,Fs5,R,R,R,R,R,R,R,D5,R,C5,R}},
};

// "Heart of the Grid" · C minor, a terse octave riff opens into a high refrain.
static const bar_t grid[] = {
    {Cm, TURBO, {C5,R,C5,R,G4,R,C5,R,R,R,Eb5,R,D5,R,C5,R}},
    {AbM, TURBO, {C5,R,C5,R,Ab4,R,C5,R,R,R,G5,R,Eb5,R,C5,R}},
    {EbM, TURBO, {Bb4,R,Bb4,R,G4,R,Eb5,R,R,R,G5,R,Eb5,R,D5,R}},
    {G7, TURBO, {B4,R,B4,R,G4,R,D5,R,R,F5,R,D5,R,B4,D5,R}},
    {Cm, TURBO, {C5,R,C5,R,G4,R,C5,R,R,G5,R,C5,R,C5,Eb5,R}},
    {AbM, TURBO, {C5,R,C5,R,Ab4,R,C5,R,R,Ab5,R,Eb5,R,C5,Eb5,R}},
    {Fm, TURBO, {F5,R,R,R,Eb5,R,R,R,C5,R,Ab4,R,C5,R,Eb5,R}},
    {G7, FILL, {D5,R,R,R,B4,R,R,R,R,R,R,R,G4,B4,D5,F5}},
    {AbM, DRIVE, {G5,R,R,R,R,R,Eb5,R,R,C5,R,R,R,R,Eb5,R}},
    {BbM, DRIVE, {F5,R,R,R,R,R,D5,R,R,Bb4,R,R,R,R,D5,R}},
    {Cm, DRIVE, {Eb5,R,R,R,G5,R,R,R,Bb5,R,R,G5,R,R,Eb5,R}},
    {EbM, DRIVE, {D5,R,R,R,R,R,Eb5,R,Bb4,R,R,R,R,R,R,R}},
    {AbM, TURBO, {Ab5,R,R,R,R,R,G5,R,R,Eb5,R,C5,R,R,Eb5,R}},
    {BbM, TURBO, {Bb5,R,R,R,R,R,F5,R,R,D5,R,Bb4,R,R,D5,R}},
    {GM, TURBO, {G5,R,R,D5,R,R,B4,R,G4,R,B4,R,D5,R,G5,R}},
    {G7, FILL, {F5,R,R,D5,R,R,B4,R,G4,R,R,R,R,R,R,R}},
};

// "Flagfall" and "Low Battery"
static const bar_t flag[] = {
    {FM, DRIVE, {F4,A4,C5,F5,R,R,E5,R,F5,R,R,R,A5,R,G5,R}},
    {GM, FILL, {G5,R,R,R,D5,R,B4,R,D5,R,G5,R,A5,R,B5,R}},
    {CM, END, {C6,R,R,R,R,R,R,R,R,R,R,R,R,R,R,R}},
};
static const bar_t loss[] = {
    {Dm, INTRO, {A4,R,R,R,F4,R,E4,R,D4,R,R,R,C4,R,A3,R}},
    {Dm, END, {D3,R,R,R,R,R,R,R,R,R,R,R,R,R,R,R}},
};

typedef struct {
    const bar_t *score;
    uint8_t count, even, odd, duty, loop;
} song_t;
#define SONG(a,b,c,d,e) {a, sizeof(a)/sizeof(bar_t), b, c, d, e}
static const song_t songs[] = {
    {0,0,0,0,0,0},
    SONG(coast,8,8,0x80,1), SONG(relay,7,7,0x40,1),
    SONG(blue,8,6,0x80,1), SONG(grid,6,6,0x40,1),
    SONG(flag,6,6,0x80,0), SONG(loss,8,8,0x80,0)
};

typedef struct {
    uint8_t notes[4], rate, env, timbre, drum, level, priority;
} cue_t;
static const cue_t cues[] = {
    {{R,R,R,R},0,0,0,0,0,0},
    {{E5,A5,R,R},2,0x71,0x40,0,0,1},
    {{G4,C5,E5,G5},4,0x92,0x80,0x55,0x62,6},
    {{D4,A4,E5,A5},3,0x72,0x40,0x42,0x93,3},
    {{G3,E3,C3,R},4,0xa2,0x80,0x55,0xb2,5},
    {{G5,C6,R,R},4,0x82,0x80,0,0,4},
    {{R,R,R,R},4,0,0,0x34,0x51,1},
    {{C5,R,R,R},4,0x92,0x80,0,0,5},
    {{C5,G5,E5,C6},4,0x82,0x40,0x32,0x61,6}
};
static uint8_t ready, playing, bar, step, wait, gate, kick, age;
static uint8_t cue, cursor, timer;
static uint16_t lead;

static void initialise(void) {
    NR52_REG = 0x80;
    NR50_REG = 0x77;
    NR51_REG = 0xff;
    NR30_REG = 0;
    for (uint8_t i=0; i<16; ++i) AUD3WAVE[i] = wave[i];
    NR30_REG = 0x80;
    ready = 1;
}

void music(uint8_t track) BANKED {
    if (!ready) initialise();
    NR12_REG = NR22_REG = NR32_REG = NR42_REG = 0;
    cue = kick = gate = wait = step = bar = 0;
    lead = 0;
    playing = track <= 6 ? track : 0;
}

static void first(uint16_t divider, uint8_t duty, uint8_t env) {
    NR10_REG = 0;
    NR11_REG = duty;
    NR12_REG = env;
    NR13_REG = (uint8_t)divider;
    NR14_REG = 0x80 | (divider >> 8);
}

static void drum(uint8_t type, uint8_t env) {
    NR42_REG = env;
    NR43_REG = type;
    NR44_REG = 0x80;
}

static void accent(void) {
    const cue_t *sound = &cues[cue];
    uint8_t n = sound->notes[cursor++];
    if (n) first(pitch[n],sound->timbre,sound->env);
    timer = sound->rate;
}

void sfx(uint8_t id) BANKED {
    if (!id || id > FX_CHECK) return;
    if (cue && cues[cue].priority > cues[id].priority) return;
    if (!ready) initialise();
    cursor = kick = 0;
    cue = id;
    if (cues[id].level) drum(cues[id].drum,cues[id].level);
    accent();
}

static const uint8_t kit[][2] = {
    {0,0}, {0x16,0x21}, {0x24,0x42}, {0x35,0x61},
    {0x44,0x82}, {0x54,0x61}
};
static const int8_t wobble[] = {0,1,2,1,0,-1,-2,-1};

void audio_tick(void) BANKED {
    if (cue && !--timer) {
        if (cursor == 4 || !cues[cue].notes[cursor]) cue = 0;
        else accent();
    }
    if (!playing) return;
    if (gate && !--gate) NR32_REG = 0;

    // The kick drops from G3 to G2 then to the floor in three frames.
    if (kick) {
        --kick;
        if (kick == 2) { NR13_REG = 198; NR14_REG = 3; }
        if (kick == 1) { NR13_REG = 100; NR14_REG = 1; }
        if (!kick) NR12_REG = 0;
    }
    // Add vibrato to held notes without re-triggering the envelope.
    if (lead && age < 42 && ++age > 8) {
        uint16_t p = lead + wobble[age & 7u];
        NR23_REG = (uint8_t)p;
        NR24_REG = (p >> 8);
    }
    if (wait) {
        --wait;
        return;
    }
    const song_t *song = &songs[playing];
    if (bar == song->count) {
        if (!song->loop) {
            playing = 0;
            return;
        }
        bar = 0;
    }
    const bar_t *row = &song->score[bar];
    const harmony_t *chord = &keys[row->chord];
    const uint8_t (*rhythm)[16] = grooves[row->groove];
    uint8_t n = row->lead[step];
    uint8_t duration = (step & 1u) ? song->odd : song->even;
    if (n) {
        lead = pitch[n];
        age = 0;
        NR21_REG = song->duty;
        NR22_REG = n >= A5 ? 0x53 : 0x74;
        NR23_REG = (uint8_t)lead;
        NR24_REG = 0x80 | (lead >> 8);
    }
    uint8_t bass = rhythm[0][step];
    if (bass) {
        n = bass == 2 ? chord->fifth : chord->root;
        if (bass == 3) n += 12;
        uint16_t p = pitch[n];
        NR32_REG = bass == 3 ? 0x40 : 0x20;
        NR33_REG = (uint8_t)p;
        NR34_REG = 0x80 | (p >> 8);
        gate = row->groove == BREAK || row->groove == END ? 32 : duration + 3;
    }
    if (!cue) {
        n = rhythm[1][step];
        if (n == 5) {
            first(pitch[G3],0x80,0x81);
            kick = 3;
        } else if (n) {
            first(pitch[chord->harp[n-1]],0x00,0x42);
        }
        n = rhythm[2][step];
        if (n) drum(kit[n][0], kit[n][1]);
    }
    wait = duration - 1;
    if (++step == 16) {
        step = 0;
        ++bar;
    }
}
