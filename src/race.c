#include "race.h"

u8 state, course, trial, rank, fuel, throttle, turbo, stun, message, clock_left;
u8 pad, press, tick, count, horizon, flash, won, personal, points, choice;
i8 lane, curve, steer, rival_lane[PILOTS], bolt_lane;
u16 distance, rival[PILOTS], bolt, elapsed, best[3];

static i16 offset, pan;
static u8 cooldown, message_time, seconds, passed, slip;
static i8 force;
u8 tempest;
static const i8 maps[3][25]={
    {0,0,22,32,30,0,-30,-30,-12,0,26,32,0,-16,-28,-36,-32,0,16,32,28,0,-18,0,0},
    {0,12,-24,-40,0,30,38,-18,-36,8,0,0,42,42,-30,-34,0,-40,6,38,-26,0,22,0,0},
    {0,-24,-42,22,44,0,-38,24,-40,-44,10,38,0,0,48,-10,-46,40,20,-44,32,-32,12,0,0}
};
static const i8 lanes[]={-31,4,32,-42,21};
static const i8 pickup[]={0,32,-24,4,44,-32,-12,24,-40,36,12,-26,0,44,-36,4};
static const u8 places[]={10,7,5,3,1,0};

static void reward(u8 amount,u8 kind,u8 sound){
    fuel=fuel>160-amount?160:fuel+amount;
    flash=16;
    message_time=36;
    message=kind;
    sfx(sound);
}
static u8 separation(i8 x){
    i16 diff=lane-x;
    return diff<0?-diff:diff;
}
static void impact(void){
    if(cooldown) return;
    throttle=throttle>96?96:throttle;
    stun=15;
    cooldown=55;
    message_time=32;
    message=IMPACT;
    sfx(FX_CRASH);
}

void reset_race(void){
    state=READY;
    clock_left=48-course*3;
    distance=elapsed=seconds=cooldown=stun=message_time=flash=0;
    lane=pan=offset=force=curve=horizon=steer=0;
    throttle=turbo=message=won=personal=passed=slip=0;
    fuel=80;
    rank=trial?1:6;
    count=150;
    bolt=2600;
    bolt_lane=pickup[course*4];
    if(tempest) bolt_lane=-bolt_lane;
    for(u8 i=0;i<PILOTS;++i){
        rival[i]=260+i*388;
        rival_lane[i]=lanes[i];
    }
    ghost_start();
    open_track();
    music(course+2);
    sfx(FX_BEEP);
}

static void helm(void){
    u8 burning=(pad&J_B) && fuel && throttle>=144 && !stun;
    if(burning){
        if(!turbo) sfx(FX_BOOST);
        --fuel;
        throttle=throttle<247?throttle+8:255;
    }else if(throttle>192) throttle-=3;
    else if((pad&J_A) && !stun) {
        if(throttle<192) ++throttle;
        if(throttle<132) ++throttle;
    }else throttle=throttle>3?throttle-3:0;
    turbo=burning;
    u8 index=distance>>11;
    i16 delta=(i16)(maps[course][index+1]-maps[course][index]);
    curve=maps[course][index]+((delta*((distance>>4)&127))>>7);
    if(tempest) curve=-curve;
    i8 target=0;
    if(!stun){
        if(pad&J_LEFT) target=-25;
        else if(pad&J_RIGHT) target=25;
    }
    if(force<target) {force+=5; if(force>target) force=target;}
    if(force>target) {force-=5; if(force<target) force=target;}
    steer=force<-5?-1:force>5?1:0;
    i8 drift=((i16)curve*throttle+256)>>9;
    pan+=drift;
    horizon=pan>>5;
    offset+=force-drift;
    if(offset>1088 || offset<-1088){
        impact();
        offset=offset<0?-1060:1060;
        force=offset<0?15:-15;
    }
    lane=offset>>4;
}

static void traffic(void){
    u8 drafting=0;
    rank=1;
    for(u8 i=0;i<PILOTS;++i){
        u16 p=rival[i];
        // Fixed speed plus quarter-step cadence per skipper.
        if(p>=FINISH){ ++rank; continue; }
        p+=18+i+((elapsed&3)<(course==0?1:course==1?3:4));
        if(course==2 && (elapsed&1)) ++p;
        if(tempest) p+=1+((elapsed&3)==0);
        rival[i]=p;
        i16 wobble=((elapsed>>1)+i*41)&127;
        if(wobble>64) wobble=128-wobble;
        rival_lane[i]=lanes[i]+((wobble-32)>>1);
        if(p>distance) ++rank;
        if(p>=FINISH || (u16)(p-distance+80)>600) continue;
        i16 gap=p-distance;
        u8 dx=separation(rival_lane[i]);
        if(gap>96 && gap<490 && dx<14) drafting=1;
        if(gap>=-24 && gap<55 && dx<23 && !cooldown){
            impact();
            force=lane<rival_lane[i]?-25:25;
        }
        if(gap<=0 && !(passed&(1u<<i))){
            passed|=1u<<i;
            if(dx>=23 && dx<=39 && !cooldown) reward(48,SKIM,FX_PASS);
        }
    }
    if(drafting && !stun){
        if(!(elapsed&3) && fuel<160) ++fuel;
        slip=4;
    }else if(slip) --slip;
    if(!message_time) message=slip?DRAFT:NONE;
}

void drive(void){
    if(flash) --flash;
    if(cooldown) --cooldown;
    if(stun) --stun;
    if(message_time && !--message_time) message=NONE;
    helm();
    ++elapsed;
    u16 last=distance;
    distance+=throttle>>3;
    if(!trial) traffic();
    ghost_tick();
    if(distance>=bolt){
        if(separation(bolt_lane)<18) reward(64,CHARGE,FX_PICKUP);
        bolt+=3072;
        bolt_lane=pickup[((bolt/3072)+course*4)&15];
        if(tempest) bolt_lane=-bolt_lane;
    }
    if(last<FINISH/2 && distance>=FINISH/2){
        reward(28,SPLIT,FX_CHECK);
        message_time=60;
    }
    if(++seconds==60) {
        seconds=0;
        if(--clock_left<6) sfx(FX_BEEP);
    }
    if(distance>=FINISH || !clock_left){
        won=distance>=FINISH && (trial || rank<=3-course);
        if(distance>=FINISH && !tempest) save_result();
        state=RESULT;
        if(won && !trial){
            points+=places[rank-1];
            if(course==2){
                state=CUP_WIN;
                if(!unlocked) unlock_cup();
            }
        }
        music(won?5:6);
    }
}
