#ifndef DIRECTSAVE_H
#define DIRECTSAVE_H

//directsave.c: SuperFW's Direct-Save (make VARIANT=superchis only)
#if SLOW_ROM_CART
int ds_init(void);
enum { DS_QUIET, DS_GAME, DS_SAVE, DS_MENU };	//what if the SD card takes nothing: say nothing, or a message in the game if it is the first
int ds_all(int where);				//one, or in any case: the game has saved something new, or in Satoru's menu
int ds_leave(void);
void ds_touch(u32 at, int size);
void ds_bytecopy(u8 *to, u8 *from, int size);
void ds_memset8(u8 *to, u8 value, int size);
#endif
#if DS_BACKGROUND
void ds_wait(void);
int ds_menu(int open);
int ds_rtc(void);
void ds_layout(int ready);
#endif

#endif
