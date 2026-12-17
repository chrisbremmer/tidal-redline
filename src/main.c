#include "race.h"

static void title(void){
    state=TITLE;
    video_off();
    SWITCH_ROM(5);
    set_bkg_palette(0,8,logo_pal);
    set_bkg_data(0,128,logo);
    set_bkg_data(128,64,logo+2048);
    set_bkg_tiles(0,0,20,18,logo_ids);
    VBK_REG=1;
    set_bkg_data(0,128,logo+3072);
    set_bkg_data(128,128,logo+5120);
    set_bkg_tiles(0,0,20,18,logo_attr);
    VBK_REG=0;
    SWITCH_ROM(3);
    set_bkg_data(192,55,letters);
    SWITCH_ROM(1);
    menu_screen();
    video_on(0);
    music(1);
}

static void lobby(void){
    if(state==GUIDE){
        if(press) title();
        return;
    }
    if(press&(J_LEFT|J_RIGHT|J_UP|J_DOWN)){
        u8 end=unlocked?4:3;
        if(press&(J_LEFT|J_UP)) choice=choice?choice-1:end;
        else choice=choice==end?0:choice+1;
        menu_screen();
        sfx(FX_SELECT);
    }else if(press&(J_SELECT|J_B)){
        state=GUIDE;
        menu_screen();
    }else if(press&(J_START|J_A)){
        points=0;
        tempest=choice==4;
        trial=choice!=0 && !tempest;
        course=trial?choice-1:0;
        reset_race();
    }
}

static void race_frame(void){
    if(state==PAUSED){
        if(press&J_SELECT) title();
        else if(press&(J_START|J_B)) {state=RACE; WY_REG=136;}
        return;
    }
    if(state==RESULT || state==CUP_WIN){
        if(state==CUP_WIN) celebrate();
        if(press&J_B) title();
        else if(press&(J_A|J_START)){
            if(state==CUP_WIN) title();
            else {
                if(won && !trial) ++course;
                reset_race();
            }
        }
        return;
    }
    if(state==READY){
        --count;
        if(count==100 || count==50) sfx(FX_BEEP);
        if(!count) {state=RACE; sfx(FX_GO);}
    }else if(press&J_START) state=PAUSED;
    else drive();
    raster();
    draw();
    bars();
    if(state>=PAUSED) panel();
}

void main(void){
    if(_cpu!=CGB_TYPE) while(1) vsync();
    cpu_fast();
    load_records();
    title();
    while(1){
        if(state==RACE || state==READY) present();
        else vsync();
        ++tick;
        u8 prev=pad;
        pad=joypad();
        press=pad&~prev;
        audio_tick();
        if(state<=GUIDE) lobby();
        else race_frame();
    }
}
