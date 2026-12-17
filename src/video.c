#include "race.h"
#include <gb/isr.h>

// The active bank of WRAM holds 8 aligned DMA sources. Each frame is a
// complete tile map below the horizon. The attribute map never moves.
__at (0xd000) u8 stream[3072];
u8 scroll[145], top[20], bottom[20];
static u8 phase;
static u8 used;

void hblank(void) CRITICAL INTERRUPT {
    SCX_REG = scroll[LY_REG];
}
ISR_VECTOR(VECTOR_STAT, hblank)

static const u16 sea_pal[3][16]={
    {RGB(2,14,23),RGB(2,17,25),RGB(7,24,28),RGB(26,31,31),
     RGB(5,16,24),RGB(31,8,9),RGB(31,25,11),RGB(31,31,26),
     RGB(5,7,18),RGB(6,9,20),RGB(17,11,22),RGB(22,20,29),
     RGB(2,2,6),RGB(6,28,30),RGB(31,26,8),RGB(31,31,26)},
    {RGB(1,15,25),RGB(2,19,26),RGB(5,24,28),RGB(28,31,31),
     RGB(2,16,23),RGB(26,6,11),RGB(31,17,4),RGB(31,31,29),
     RGB(3,8,16),RGB(3,11,18),RGB(6,18,25),RGB(15,22,27),
     RGB(2,2,6),RGB(6,28,30),RGB(31,26,8),RGB(31,31,26)},
    {RGB(4,6,17),RGB(6,7,20),RGB(12,9,24),RGB(28,31,31),
     RGB(8,6,20),RGB(31,5,20),RGB(3,27,31),RGB(31,27,31),
     RGB(2,2,9),RGB(2,3,12),RGB(4,8,19),RGB(13,18,31),
     RGB(2,2,6),RGB(6,28,30),RGB(31,26,8),RGB(31,31,26)}
};
#define WHITE RGB(31,31,27)
#define INK RGB(1,2,7)
static const u16 paints[]={
    0,WHITE,RGB(31,4,6),INK, 0,WHITE,RGB(31,22,0),INK,
    0,WHITE,RGB(5,31,20),INK, 0,WHITE,RGB(23,6,31),INK,
    0,WHITE,RGB(31,27,2),INK, 0,WHITE,RGB(5,29,31),RGB(1,14,25),
    0,WHITE,RGB(31,27,5),RGB(31,6,2), 0,WHITE,RGB(31,7,8),INK};

void video_off(void){
    set_interrupts(VBL_IFLAG);
    STAT_REG=0;
    DISPLAY_OFF;
    LCDC_REG=LCDCF_BGON|LCDCF_OBJ16|LCDCF_WIN9C00;
    SCY_REG=SCX_REG=0;
    VBK_REG=0;
    hide_sprites_range(0,40);
}
void video_on(u8 race){
    if(race){
        WX_REG=7; WY_REG=136;
        SHOW_SPRITES; SHOW_WIN;
        STAT_REG=STATF_MODE00;
        IF_REG=0;
        set_interrupts(LCD_IFLAG|VBL_IFLAG);
    }
    DISPLAY_ON;
}

void open_track(void){
    video_off();
    SWITCH_ROM(2);
    const u8 *ts = course==0?sky0:course==1?sky1:sky2;
    set_bkg_palette(0,4,course==0?sky_pal0:course==1?sky_pal1:sky_pal2);
    set_bkg_palette(4,4,sea_pal[course]);
    set_sprite_palette(0,8,paints);
    set_bkg_data(0,128,ts);
    set_bkg_data(128,64,ts+2048);
    set_bkg_tiles(0,0,32,6,course==0?sky_ids0:course==1?sky_ids1:sky_ids2);
    VBK_REG=1;
    set_bkg_tiles(0,0,32,6,course==0?sky_attr0:course==1?sky_attr1:sky_attr2);
    SWITCH_ROM(3);
    set_bkg_tiles(0,6,32,12,surface);
    set_bkg_data(0,128,sea);
    set_bkg_data(128,(sizeof(sea)/16)-128,sea+2048);
    fill_win_rect(0,0,20,18,7);
    fill_bkg_rect(0,0,20,1,7);
    VBK_REG=0;
    set_bkg_data(192,55,letters);
    set_sprite_data(0,48,boats);
    set_sprite_data(48,48,effects);
    memcpy(stream,strips,sizeof(strips));
    set_bkg_tiles(0,6,32,12,stream);
    fill_win_rect(0,0,20,18,192);
    fill_bkg_rect(0,0,20,1,192);
    SWITCH_ROM(1);
    memset(scroll,0,sizeof(scroll));
    phase=0;
    raster();
    draw();
    video_on(1);
}

void raster(void){
    // HBlank on line n sets horizontal scroll for line n+1.
    const u8 *a=lateral+((u16)((lane+72)>>1))*96u;
    const u8 *b=turn+((u16)((curve+48)>>1))*96u;
    memset(scroll+7,horizon,40);
    u8 *p=scroll+47;
    for(u8 i=24;i;--i) {
        *p++=*a++ + *b++; *p++=*a++ + *b++;
        *p++=*a++ + *b++; *p++=*a++ + *b++;
    }
}
void present(void){
    vsync();
    SCX_REG=0;
    u8 next=(distance>>6)&7;
    if(next!=phase){
        phase=next;
        HDMA1_REG=0xd0+(next*3>>1);
        HDMA2_REG=(next&1)?128:0;
        HDMA3_REG=0x18; HDMA4_REG=0xc0;
        HDMA5_REG=23;
    }
    set_bkg_tiles(0,0,20,1,top);
    set_win_tiles(0,0,20,1,bottom);
}

// All positions are screen-space centres at the waterline.
static void sprite(i16 x,u8 y,u8 tile,u8 ink,u8 width){
    x+=8-width*4;
    while(width--){
        if(x>0 && x<168 && used<40){
            shadow_OAM[used].x=x;
            shadow_OAM[used].y=y;
            shadow_OAM[used].tile=tile;
            shadow_OAM[used].prop=ink;
            ++used;
        }
        x+=8;
        tile+=(ink&S_FLIPX)?-2:2;
    }
}
static i16 project(i8 position,u8 z){
    return 80+(i8)(48-scroll[47+z])+(((i16)position*(z+5))/72);
}
static u8 plane(i16 gap){return depth[((u16)(gap+80))>>3];}

void draw(void){
    used=0;
    u8 anim=(tick>>2)&1;
    u8 y=115+((tick>>3)&1);
    i8 lean=steer;
    if(stun) lean=(tick&4)?-1:1;
    sprite(80,y,lean<0?8:lean>0?14:0,lean>0?S_FLIPX:0,4);
    if(throttle>8){
        u8 jet=48+2*anim+(turbo?4:0), color=turbo?6:5;
        sprite(69,y+13,jet,color,1);
        sprite(91,y+13,jet,color|S_FLIPX,1);
    }
    if(stun){
        sprite(60,118,72+4*anim,5,2);
        sprite(100,118,72+4*anim,5,2);
    }else if(flash) {
        sprite(58,y-3,88+(tick&6),6,1);
        sprite(102,y-8,88+((tick+2)&6),6,1);
    }
    for(u8 i=0;i<PILOTS;i++){
        i16 gap=rival[i]-distance;
        if(gap < -75 || gap>3200 || trial) continue;
        u8 z=plane(gap), w=z>=48?3:z>=23?2:1;
        i16 x=project(rival_lane[i],z);
        sprite(x,48+z,w==3?16:w==2?24:32,1+i%3,w);
        if(w>1) sprite(x,59+z,48+2*anim,5,1);
    }
    i16 gap=bolt-distance;
    if(gap>=0 && gap<3100){
        u8 z=plane(gap);
        sprite(project(bolt_lane,z),48+z-anim,z>=42?40:64+(z>=30?6:z>=20?4:z>=12?2:0),4,z>=42?2:1);
    }
    // Paired course markers and a bank of directional signs.
    u16 d=512-(distance&511);
    for(u8 i=0;i<4;i++,d+=512){
        u8 z=plane(d);
        i16 x=project(0,z);
        u8 edge=z+9;
        u8 t=z>42?62:z>23?60:z>12?58:56;
        sprite(x-edge,48+z,t,7,1);
        sprite(x+edge,48+z,t,7|S_FLIPX,1);
        if(i==0 && (curve>20 || curve<-20)){
            sprite(curve>0?x-edge:x+edge,43+z,curve>0?82:80,curve>0?4|S_FLIPX:4,2);
        }
    }
    hide_sprites_range(used,40);
}
