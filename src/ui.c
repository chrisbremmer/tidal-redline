#pragma bank 6
#include "race.h"
static const char *const names[]={"SUNSET KEY","ICE NARROWS","NEON HARBOR"};
static u8 row[20];

static u8 glyph(char c){
    if(c>='A' && c<='Z') return 203+c-'A';
    if(c>='0' && c<='9') return 193+c-'0';
    switch(c){
        case ':':return 229;
        case '.':return 230;
        case '/':return 231;
        case '-':return 232;
        case '!':return 233;
        case '>':return 234;
        case '<':return 235;
        case '+':return 236;
        case '*':return 237;
    }
    return 192;
}
void text(u8 *dest,u8 x,const char *s){
    while(*s && x<20) dest[x++]=glyph(*s++);
}
void number(u8 *dest,u8 x,u16 value,u8 len){
    // HUD fields are bounded by 999. Keep division off the hot path.
    u8 digit=193;
    if(len==3){
        while(value>=100){ ++digit; value-=100; }
        dest[x++]=digit;
        digit=193;
    }
    while(value>=10){ ++digit; value-=10; }
    dest[x++]=digit;
    dest[x]=193+value;
}
static void timer(u8 *dest,u8 x,u16 frames){
    if(!frames) {text(dest,x,"--.--"); return;}
    number(dest,x,frames/60,2);
    dest[x+2]=230;
    number(dest,x+3,(frames%60)*100/60,2);
}
static void center(const char *s){
    memset(row,192,20);
    text(row,(20-strlen(s))>>1,s);
}
static void line(u8 y,const char *s){
    center(s);
    if(state<=GUIDE) set_bkg_tiles(0,y,20,1,row);
    else set_win_tiles(0,y,20,1,row);
}

void menu_screen(void) BANKED{
    if(state==GUIDE){
        VBK_REG=1;
        fill_bkg_rect(0,0,20,18,7);
        VBK_REG=0;
        fill_bkg_rect(0,0,20,18,192);
        line(1,"- PILOT SCHOOL -");
        line(3,"A  THROTTLE");
        line(4,"B  BURN BOOST");
        line(5,"LEFT RIGHT  STEER");
        line(6,"START  PAUSE");
        line(8,"DRAFT THEN SLIP BY");
        line(9,"CLOSE TO A RIVAL");
        line(10,"FOR EXTRA CHARGE");
        line(11,"GRAB BOLTS TOO!");
        line(13,"CUP TARGETS");
        line(14,"TOP 3  TOP 2  WIN");
        line(16,"A  BACK");
        return;
    }
    if(choice==4){
        line(14,"* TEMPEST CUP *");
        line(15,"<  MIRROR STORM  >");
        line(16,"FASTER RIVALS");
        line(17,"A RACE    B GUIDE");
        return;
    }
    line(14,choice? (best[choice-1]?"TIME TRIAL + GHOST":"TIME TRIAL"):"- WORLD CUP -");
    center(choice? names[choice-1]:"THREE RACES");
    row[1]=235; row[18]=234;
    set_bkg_tiles(0,15,20,1,row);
    if(choice){
        center("BEST  --.--");
        timer(row,10,best[choice-1]);
        set_bkg_tiles(0,16,20,1,row);
    }else line(16,unlocked?"LEFT FOR TEMPEST":"");
    line(17,"A RACE    B GUIDE");
}
void bars(void) BANKED{
    memset(top,192,20); memset(bottom,192,20);
    if(trial) text(top,0,"SOLO");
    else {
        text(top,0,"P /6");
        top[1]=193+rank;
    }
    top[5]=222; top[6]=229;
    number(top,7,clock_left,2);
    top[9]=221;
    number(top,13,throttle,3);
    text(top,17,"KMH");
    bottom[0]=237;
    for(u8 i=0;i<10;i++){
        u8 level=fuel>>1;
        bottom[i+1]=238+(level>8*i+8?8:level>8*i?level-8*i:0);
    }
    if(state==READY){
        center(trial && best[course]?"GHOST RACE":names[course]);
        memcpy(bottom,row,20);
        text(top,5,"READY ");
        top[11]=194+((count-1)/50);
    }else if(elapsed<42) text(bottom,13,"GO!");
    else if(message==CHARGE) text(bottom,13,"POWER");
    else if(message==SKIM) text(bottom,13,"SKIM!");
    else if(message==SPLIT) text(bottom,13,"HALF");
    else if(message==IMPACT) text(bottom,13,"CRASH");
    else if(distance>46500u) text(bottom,13,"FINISH!");
    else if(turbo) text(bottom,13,"BURN!");
    else if(message==DRAFT) text(bottom,13,"DRAFT");
    else{
        number(bottom,14,((distance>>8)*100u)/192u,2);
        text(bottom,16,"/100");
    }
}

void panel(void) BANKED{
    hide_sprites_range(0,40);
    fill_win_rect(0,0,20,12,192);
    fill_win_rect(0,0,20,1,246);
    fill_win_rect(0,10,20,1,246);
    if(state==PAUSED){
        line(1,"- PAUSED -");
        line(3,names[course]);
        line(5,trial?"BEAT YOUR RECORD":course==0?"FINISH TOP 3":course==1?"FINISH TOP 2":"TAKE FIRST PLACE");
        line(7,"START  RESUME");
        line(9,"SELECT  QUIT");
    }else{
        line(1,state==CUP_WIN?"* CUP CHAMPION *":won?(trial?"TIME TRIAL":"QUALIFIED!"):(clock_left?"KNOCKED OUT":"TIME UP"));
        line(2,names[course]);
        center("PLACE   1/6");
        if(trial) center("SOLO");
        else row[12]=193+rank;
        set_win_tiles(0,3,20,1,row);
        center("TIME    --.--");
        timer(row,11,elapsed);
        set_win_tiles(0,4,20,1,row);
        if(tempest) center("TEMPEST CUP");
        else {
            center("BEST    --.--");
            timer(row,11,best[course]);
        }
        set_win_tiles(0,5,20,1,row);
        if(state==CUP_WIN){
            line(6,tempest?"STORM MASTER":"TEMPEST UNLOCKED");
            center("CUP POINTS   00/30");
            number(row,14,points,2);
            set_win_tiles(0,7,20,1,row);
        }else if(personal) line(7,"NEW RECORD!");
        else if(!trial && !won) line(7,course==0?"TARGET TOP 3":course==1?"TARGET TOP 2":"TARGET FIRST");
        line(9,state==CUP_WIN?"A  TITLE":(won && !trial)?"A NEXT   B TITLE":"A RETRY   B TITLE");
    }
    WY_REG=56;
}
