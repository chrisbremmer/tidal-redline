#include "race.h"

// At most 48 seconds x 60 Hz / 8 plus a final sample.
// One trace lives in working RAM. The three rivals live in battery RAM.
typedef struct {u16 d; i8 x;} sample_t;
#define SAMPLES 362
static sample_t trace[SAMPLES];
static volatile sample_t *const tape=(volatile sample_t *)0xa100;
static volatile u16 *const scores=(volatile u16 *)0xa000;
static volatile sample_t *other;
static u16 index;
u8 ghost_active;
u16 ghost_d;
i8 ghost_x;

void ghost_start(void){
    index=0;
    trace[0].x=0;
    trace[0].d=0;
    ghost_x=ghost_d=0;
    ghost_active=trial && best[course];
    other=tape+SAMPLES*course;
}

void ghost_tick(void){
    u8 t=elapsed&7;
    if(ghost_active){
        if(elapsed>=best[course]) ghost_active=0;
        else{
            ENABLE_RAM;
            u16 d=other[index].d;
            i8 x=other[index].x;
            ghost_d=d+(((other[index+1].d-d)*t)>>3);
            ghost_x=x+(((i16)(other[index+1].x-x)*t)>>3);
            DISABLE_RAM;
        }
    }
    if(!t || distance>=FINISH){
        ++index;
        trace[index].x=lane;
        trace[index].d=distance;
    }
}

static u16 checksum(volatile sample_t *p,u16 n){
    u16 sum=0x8315;
    while(n--){
        sum=(sum<<3)|(sum>>13);
        sum^=p->d;
        sum+=p->x;
        ++p;
    }
    return sum;
}

u8 unlocked;
void unlock_cup(void){
    ENABLE_RAM;
    scores[32]=0x52ac;
    scores[33]=0xad53;
    DISABLE_RAM;
    unlocked=1;
}

void load_records(void) BANKED{
    ENABLE_RAM;
    unlocked=scores[32]==0x52ac && scores[33]==0xad53;
    for(u8 i=0;i<3;i++){
        u16 v=scores[3*i];
        if(v>=1500 && v<=2880 && (v^scores[3*i+1])==65535u &&
            checksum(tape+i*SAMPLES,1+((v+7)>>3))==scores[3*i+2])
            best[i]=v;
    }
    DISABLE_RAM;
}
void save_result(void) BANKED{
    if(best[course] && best[course]<=elapsed) return;
    personal=1;
    best[course]=elapsed;
    ENABLE_RAM;
    u8 k=course*3;
    scores[k]=0;
    memcpy((void *)other,trace,(index+1)*sizeof(sample_t));
    scores[k+2]=checksum(trace,index+1);
    scores[k+1]=~elapsed;
    scores[k]=elapsed;
    DISABLE_RAM;
}
