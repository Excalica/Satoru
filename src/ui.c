#include "includes.h"
#include "cheats.h"
#include "rtcmenu.h"

EWRAM_BSS u8 autoA,autoB;				//0=off, 1=on, 2=R
extern u8 stime;			//(sgbattr.c)
EWRAM_BSS u8 autostate=0;	//bit 0: load the state at the start, bit 1: no auto save (AUTOSAVE_OFF)
EWRAM_BSS int main_ui_selection;
u32 ui_sound;	//ui.h (4 bytes of IWRAM: .sbss must not grow)
//EWRAM_BSS int selected;//selected menuitem.  used by all menus.
//EWRAM_BSS u32 oldkey;//init this before using getmenuinput

#ifndef ARRSIZE
#define ARRSIZE(xxxx) (sizeof((xxxx))/sizeof((xxxx)[0]))
#endif

int savestate(void* dest){return 0;}
void loadstate(int foo, void* dest){}

#if !CARTSRAM
//void savestatemenu(){} void loadstatemenu(){} void managesram(){}
void quicksave(){} void quickload(){}
#endif

EWRAM_BSS char str[32]; //ZOMG global variable!
int print_2_func(int row, const char *src1, const char *src2);
const char *palette_name(int index, char *buf);
int palette_builtin_count(void);
int print_1_func(int row, const char *src1, const char *src2);
int strmerge_str(int unused, const char *src1, const char *src2);
int text2_str(int row);
int text1_str(int row);
//#if CHEATFINDER
//int print_cheatfinder_line_func(int row, const char *oper, int value);
//#endif

int print_1_func(int row,const char *src1,const char *src2)
{
	row=strmerge_str(row,src1,src2);
	return text1_str(row);
}

int print_2_func(int row,const char *src1,const char  *src2)
{
	row=strmerge_str(row,src1,src2);
	return text2_str(row);
}
int strmerge_str(int unused, const char  *src1,const char  *src2) {
	char *dst=str;
	if(dst!=src1)
		strcpy(dst,src1);
	strcat(dst,src2);
	return unused;
}

int text1_str(int row)
{
	drawtext(row+7,str,selected==row);
	return row+1;
}
int text2_str(int row)
{
	chipline(35+row+2,str,selected==row);
	return row+1;
}

#define print_1(xxxx,yyyy) row=print_1_func(row,(xxxx),(yyyy))
#define print_2(xxxx,yyyy) row=print_2_func(row,(xxxx),(yyyy))
#define print_1_1(xxxx) row=text(row,(xxxx));
#define print_2_1(xxxx) row=text2(row,(xxxx));
#define L LANG

//submenu title: its menu tile and name, in the accent colour
//A list menu's title (a menu tile and the name) and, top right, the small S logo of the ROM menu:
//3x5 menu tiles in the design's two logo colours. title3: without the logo (Display, where the
//game shows through behind the menu, and its design list, which has the icon tiles there)
static void title3(const char *tile, const char *name)
{
	strcpy(str, tile);
	strcat(str, name);
	drawtext(33, str, -2);
}
static void title2(const char *tile, const char *name)
{
	static const char *const logo[5] = { "###", "#  ", "###", "  $", "$$$" };
	int r;
	title3(tile, name);
	for (r = 0; r < 5; r++)
	{
		drawtextat(32 + r, 26, logo[r], 0);
	}
}

void langset()
{
	language = language + 1 < LANG_COUNT ? language + 1 : 0;
}

//#define MENU2ITEMS 8+SPEEDHACKS_OLD			//othermenu items
//#define MENU3ITEMS 3			//displaymenu items

const fptr multifnlist[]={autoBset,autoAset,langset,ui3,ui2,ui4,
sleep_,restart,exit_,credits};

const fptr fnlist1[]={autoBset,autoAset,langset,ui3,ui2,ui4,
#if CARTSRAM
savestatemenu,loadstatemenu,managesram,
#endif
sleep_,
restart,exit_,credits};

const fptr fnlist2[]={vblset,fpsset,sleepset,autostateset,loadaskset,autosaveset,
#if SPEEDHACKS_OLD
autodetect_speedhack,
#endif
changeautoborder};
const fptr fnlist3[]={chpalette,brightset,colorset,screenset,fsrateset,fslinepalset,sgbpalnum,satoruborderset,designset};

const fptr fnlist4[]={
#if SPEEDHACKS_OLD
autodetect_speedhack,
#endif
timermode,changelcdhack,ewramset,romspeedset}; //,changedmamode};

const fptr fnlist5[]={autoBset,autoAset,swapAB,menukeyset};	//buttons (a tile of the icon menu)
const fptr fnlist6[]={gbmodeset,gbatype};	//GB mode (a tile of the icon menu)

const fptr *const fnlistX[]={fnlist1,multifnlist,fnlist2,fnlist3,fnlist4,fnlist5,fnlist6};

//How many values each entry above steps through (0: not a value, e.g. a submenu): Right or A takes
//the next value, Left the previous one (the function called count-1 times).
static const char rate_30[]="30";	//for fsratetxt. In a gap here: as a text of its own it could be the end of another one, of the version for example
				//(config.h), and with the next version all behind it would move
static const u8 vals_multi[]={3,3,LANG_COUNT,0,0,0,
0,0,0,0};
static const u8 vals1[]={3,3,LANG_COUNT,0,0,0,
#if CARTSRAM
0,0,0,
#endif
0,
0,0,0};
static const u8 vals2[]={3,2,4,2,2,2,
#if SPEEDHACKS_OLD
0,
#endif
2};
static const u8 vals3[]={0,5,2,4,5,2,4,4,0};
static const u8 vals4[]={
#if SPEEDHACKS_OLD
0,
#endif
2,4,2,2};
static const u8 vals5[]={3,3,2,2};
static const u8 vals6[]={3,2};
static const u8 *const valsX[]={vals1,vals_multi,vals2,vals3,vals4,vals5,vals6};

//Left/Right on a value entry: the previous/next value. Returns 1 when something changed.
static int menu_step(int menunr, int sel, int key)
{
	int n = valsX[menunr][sel];
	if (!n)
	{
		return 0;
	}
	for (n = key & LEFT ? n - 1 : 1; n > 0; n--)
	{
		fnlistX[menunr][sel]();
	}
	return 1;
}
const fptr drawuiX[]={drawui1,drawui1,drawui2,drawui3,drawui4,drawui5,drawui6};
const char MENUXITEMS[]=
{
	ARRSIZE(fnlist1),ARRSIZE(multifnlist),ARRSIZE(fnlist2),ARRSIZE(fnlist3),ARRSIZE(fnlist4),ARRSIZE(fnlist5),ARRSIZE(fnlist6)
};
typedef char vals_match_fnlists[(ARRSIZE(vals1)==ARRSIZE(fnlist1) && ARRSIZE(vals_multi)==ARRSIZE(multifnlist)
	&& ARRSIZE(vals2)==ARRSIZE(fnlist2) && ARRSIZE(vals3)==ARRSIZE(fnlist3) && ARRSIZE(vals4)==ARRSIZE(fnlist4)
	&& ARRSIZE(vals5)==ARRSIZE(fnlist5) && ARRSIZE(vals6)==ARRSIZE(fnlist6)) ? 1 : -1];

/*
u32 getmenuinput(int menuitems)
{
	u32 keyhit;
	u32 tmp;
	int sel=selected;

	waitframe();		//(polling REG_P1 too fast seems to cause problems)
	tmp=~REG_P1;
	keyhit=(oldkey^tmp)&tmp;
	oldkey=tmp;
	if(keyhit&UP)
		sel=(sel+menuitems-1)%menuitems;
	if(keyhit&DOWN)
		sel=(sel+1)%menuitems;
	if(keyhit&RIGHT) {
		sel+=10;
		if(sel>menuitems-1) sel=menuitems-1;
	}
	if(keyhit&LEFT) {
		sel-=10;
		if(sel<0) sel=0;
	}
	if((oldkey&(L_BTN+R_BTN))!=L_BTN+R_BTN)
		keyhit&=~(L_BTN+R_BTN);
	selected=sel;
	return keyhit;
}
*/

//Icon menu: the main menu is pages of 4x2 tiles, each a 48x48 picture with its name below
//(tools/menuicons/make_icons.py draws them). The pictures are GBA sprites, 4 a tile (32x32,
//16x32, 32x16, 16x16), with sprite palettes 14 (not selected) and 15 (selected), which no game
//mode uses. Their cells go where the game's sprite tiles are (0x06014000, cell 512 on; the
//other half of the sprite cells is the ROM cache, cache.c): those are a copy of the BG tiles
//at 0x06000000 (lcd.s writes every tile to both), so icons_hide copies them back from there.
//While the tiles show, ui_icons keeps vbl_display (fullscreen.s) from writing the game's sprites; the
//tiles are semi-transparent sprites with BLDALPHA 16:0, which the menu's darkening leaves
//alone (lcd.s _add_ui_border_2). The names are text (L->tile). A tile runs a function of the
//menus below or opens one of them.
extern const u8 menuiconspal_bin[];
extern u32 ui_icons;
enum { T_SAVE, T_LOAD, T_DISPLAY, T_PALETTE, T_BUTTONS, T_OPTIONS, T_SPEED, T_LANG,
	T_SRAM, T_SLEEP, T_RESTART, T_EXIT, T_CREDITS, T_LINK, T_MBOOT, T_CLOCK, T_GBMODE, T_CHEATS };	//(make_icons.py's order)
typedef struct { u8 id; fptr fn; } tile_t;
static void tile_palette(void);
static void rtc_menu(void);
static void cheats_menu(void);
static void tile_name(int sel, int on);
static void tile_names(void);
static const tile_t tiles_cart[] = {
#if CARTSRAM
	{T_SAVE,savestatemenu}, {T_LOAD,loadstatemenu},
#endif
	{T_DISPLAY,ui3}, {T_PALETTE,tile_palette}, {T_BUTTONS,ui5}, {T_OPTIONS,ui2}, {T_SPEED,ui4},
	{T_LANG,langset}, {T_GBMODE,ui6},
#if CARTSRAM
	{T_SRAM,managesram},
#endif
	{T_CLOCK,rtc_menu}, {T_CHEATS,cheats_menu},
	{T_SLEEP,sleep_},
	{T_RESTART,restart}, {T_EXIT,exit_}, {T_CREDITS,credits}};
static const tile_t tiles_multi[] = {
	{T_DISPLAY,ui3}, {T_PALETTE,tile_palette}, {T_BUTTONS,ui5}, {T_OPTIONS,ui2}, {T_SPEED,ui4},
	{T_LANG,langset}, {T_GBMODE,ui6}, {T_CLOCK,rtc_menu}, {T_CHEATS,cheats_menu},
	{T_SLEEP,sleep_}, {T_RESTART,restart}, {T_EXIT,exit_}, {T_CREDITS,credits}};
#define UI_MB ((u32)textstart<0x8000000)		//running from RAM (multiboot): no cart SRAM
//The clock tile is there only for a game with a clock (rtc.c clock_kind), the cheats tile only
//for a game the cheat tables have cheats for (cheats.c)
static int tile_hidden(int id)
{
	cheat_list_t l;
	return (id == T_CLOCK && clock_kind() == CLK_NONE) || (id == T_CHEATS && cheat_game(&l) <= 0);
}
static const tile_t * __attribute__((noinline)) grid_at(int i)	//(not in ui(): its stack)
{
	const tile_t *t = UI_MB ? tiles_multi : tiles_cart;
	int n = UI_MB ? ARRSIZE(tiles_multi) : ARRSIZE(tiles_cart), k;
	for (k = 0; k < n; k++)
	{
		if (tile_hidden(t[k].id))
		{
			continue;
		}
		if (i-- == 0)
		{
			return &t[k];
		}
	}
	return t;
}
//The ids of up to n tiles from tile first on: how many there are. For a whole page at once, as tile_hidden asks the
//cheat tables: with grid_at for every tile a page was not drawn before the screen came to it
static int grid_ids(int first, int n, u8 *id)
{
	const tile_t *t = UI_MB ? tiles_multi : tiles_cart;
	int all = UI_MB ? ARRSIZE(tiles_multi) : ARRSIZE(tiles_cart), k, got = 0;
	for (k = 0; k < all && got < n; k++)
	{
		if (!tile_hidden(t[k].id) && first-- <= 0)
		{
			id[got++] = t[k].id;
		}
	}
	return got;
}
static int grid_count(void)
{
	return (UI_MB ? ARRSIZE(tiles_multi) : ARRSIZE(tiles_cart)) - tile_hidden(T_CLOCK) - tile_hidden(T_CHEATS);
}
#define grid_n grid_count()
#define TILES_PAGE 8
#define ICON_BYTES 1152		//36 cells
#define ICON_VRAM ((u8*)0x06014000)
#define ICON_CELL 512
#define AGB_OAM16 ((u16*)0x07000000)
//The game's DISPCNT for each line (lcd.s, both buffers) has sprites off where the game has
//them off: for some lines (Hugo: its status bar) or all of them (its LCD off). While the tiles
//show, every line has them on; what the buffers held is kept behind the tiles' cells, which
//icons_hide restores with them.
extern u16 DISPCNTBUFF[], DISPCNTBUFF2[];
#define ICON_KEEP ((u16*)(ICON_VRAM + TILES_PAGE * ICON_BYTES))
#define ICON_KEEP_BYTES (2 * 144 * 2)
#define SNOW_BYTES 96			//the Christmas design's flakes, 3 cells behind that
#define SNOW_VRAM ((u32*)(ICON_VRAM + TILES_PAGE * ICON_BYTES + ICON_KEEP_BYTES))
#define SNOW_CELL (ICON_CELL + (TILES_PAGE * ICON_BYTES + ICON_KEEP_BYTES) / 32)
#define SNOW_FLAKES 16
#define SNOW_OAM 80			//(the tiles' sprites are 96-127)

static void icons_blank(void)		//no sprite on screen, the game's stay away (ui_icons: 1, or 2
{					//with the tiles' pictures loaded)
	int i;
	if (!ui_icons)
	{
		ui_icons = 1;
	}
	for (i = 0; i < 128; i++)
	{
		AGB_OAM16[i * 4] = 0x02A0;
	}
}
static void icons_hide(void)		//the sprites back to the game (vbl_display writes its 40)
{
	int loaded = ui_icons == 2;
	icons_blank();
	if (loaded)
	{
		memcpy32(DISPCNTBUFF, ICON_KEEP, 288);
		memcpy32(DISPCNTBUFF2, ICON_KEEP + 144, 288);
		memcpy32(ICON_VRAM, (u8*)0x06000000, TILES_PAGE * ICON_BYTES + ICON_KEEP_BYTES + SNOW_BYTES);	//the game's sprite tiles
	}
	ui_icons = 0;
}
static void icons_take(void)		//the sprites for the menu: the game's kept (icons_hide)
{
	int k;
	icons_blank();
	if (ui_icons != 2)
	{
		memcpy32(ICON_KEEP, DISPCNTBUFF, 288);
		memcpy32(ICON_KEEP + 144, DISPCNTBUFF2, 288);
		for (k = 0; k < 144; k++)
		{
			DISPCNTBUFF[k] |= 0x1000;
			DISPCNTBUFF2[k] |= 0x1000;
		}
	}
	ui_icons = 2;
}
//The Christmas design: snow falls behind the icon tiles and the texts, in their colour 1. Only while tiles show; nothing of
//it is kept anywhere.
//Each design has a plate for its tiles, and all have the same pictograms, laid over it (plates.bin):
//18 pictograms of 2 bits a pixel, an offset for each design, there its 2 palettes and the
//plate (LZ77)
extern const u8 plates_bin[];
#define PICTO_BYTES 576
static const u8 *icon_plate(void)
{
	return plates_bin + ((const u32*)(plates_bin + (T_CHEATS + 1) * PICTO_BYTES))[DESIGN_NOW < DESIGN_COUNT ? DESIGN_NOW : 0];
}
#define icon_colours icon_plate		//(the icon tiles' 2 palettes are in front of it)
static void icon_pictogram(u32 *v, int id)	//tile id's onto the plate at v
{
	static const u8 cells[4][4] = { { 0, 0, 2, 16 }, { 4, 0, 1, 8 }, { 0, 4, 2, 8 }, { 4, 4, 1, 4 } };	//the sprites: x, y, log2 of the width, cells
	const u16 *m = (const u16*)(plates_bin + id * PICTO_BYTES);
	int s, c, y;
	for (s = 0; s < 4; s++)
	{
		for (c = 0; c < cells[s][3]; c++)
		{
			int left = 8 * (cells[s][0] + (c & ((1 << cells[s][2]) - 1))), top = 8 * (cells[s][1] + (c >> cells[s][2]));
			for (y = 0; y < 8; y++, v++)
			{
				u32 bits = *m++, one, two, three;
				if (!bits)
				{
					continue;
				}
				bits = (bits | bits << 8) & 0x00FF00FF;		//4 bits a pixel
				bits = (bits | bits << 4) & 0x0F0F0F0F;
				bits = (bits | bits << 2) & 0x33333333;
				one = bits & 0x11111111;
				two = bits >> 1 & 0x11111111;
				three = one & two;
				bits = (one | two) * 15;
				one ^= three;
				two ^= three;
				one = one * 10 + two * 11 + three * 13;
				if (two)		//the inside: 11, but 12 as long as 22x + 28y < 1444
				{
					int n = ((1465 - 28 * (top + y)) * 745 >> 14) - left;	//(745 >> 14: / 22)
					one += n >= 8 ? two : n > 0 ? two & ((1 << 4 * n) - 1) : 0;
				}
				*v = (*v & ~bits) | one;
			}
		}
	}
}
static void icon_pictures(int n, const u8 *id)	//the pictures of n tiles into the cells
{
	u8 *to = ICON_VRAM + n * ICON_BYTES;
	LZ77UnCompVram(icon_plate() + 64, (u16*)ICON_VRAM);
	while (--n >= 0)
	{
		to -= ICON_BYTES;
		if (n)
		{
			memcpy32(to, ICON_VRAM, ICON_BYTES);	//(the first tile's cells have the plate until the end)
		}
		icon_pictogram((u32*)to, id[n]);
	}
}
static void glitter_draw(int t)			//the white design: gold sparks that flash up here and there
{
	static const u32 spark[SNOW_BYTES / 4] = {
		0x00000000, 0x00000000, 0x00004000, 0x00043400, 0x00004000, 0, 0, 0,
		0x00000000, 0x00004000, 0x00003000, 0x00432340, 0x00003000, 0x00004000, 0, 0,
		0x00004000, 0x00003000, 0x00402040, 0x04322234, 0x00402040, 0x00003000, 0x00004000, 0 };
	static const u8 size[8] = { 0, 1, 2, 2, 1, 0, 3, 3 };	//(3: none)
	int i;
	memcpy32(SNOW_VRAM, spark, SNOW_BYTES);
	for (i = 0; i < SNOW_FLAKES; i++)
	{
		u16 *o = AGB_OAM16 + (SNOW_OAM + i) * 4;
		int s = t + i * 29, k = size[(s >> 3) & 7], n = (s >> 6) * 7 + i;	//another place each time
		o[1] = (n * 97 + 13) % 236;
		o[2] = (SNOW_CELL + (k & 3) % 3) | 1 << 10 | 14 << 12;
		o[0] = k == 3 ? 0x02A0 : ((n * 57 + 5) % 154) | 0x0400;
	}
}
static void snow_fall(int t)			//every frame t the tiles show (after icons_take)
{
	static const u32 flake[SNOW_BYTES / 4] = {
		0x00000000, 0x00010000, 0x00111000, 0x00010000, 0, 0, 0, 0,
		0x00000000, 0x00011000, 0x00011000, 0x00000000, 0, 0, 0, 0,
		0x00010000, 0x01010100, 0x00111000, 0x11111110, 0x00111000, 0x01010100, 0x00010000, 0 };
	int i;
	if (DESIGN_NOW == DESIGN_WHITE)
	{
		glitter_draw(t);
	}
	if (DESIGN_NOW != DESIGN_XMAS)
	{
		return;
	}
	memcpy32(SNOW_VRAM, flake, SNOW_BYTES);
	for (i = 0; i < SNOW_FLAKES; i++)
	{
		u16 *o = AGB_OAM16 + (SNOW_OAM + i) * 4;
		int kind = i & 3 ? i & 1 : 2;		//a quarter big ones, and the bigger the faster
		int w = (t + i * 23) >> 3 & 31;		//swaying
		int y = (((t * (kind == 2 ? 5 : kind == 0 ? 4 : 3)) >> 3) + i * 57) % 176 - 8;
		int x = (i * 97 + 13) % 240 + (w < 16 ? w : 31 - w) / 2 - 8;
		o[1] = x & 511;
		o[2] = (SNOW_CELL + kind) | 1 << 10 | (kind == 1 ? 14 : 15) << 12;	//(priority 1: behind the texts and tiles)
		o[0] = (y & 255) | 0x0400;
	}
}
static void snow_none(void)
{
	int i;
	for (i = 0; i < SNOW_FLAKES; i++)
	{
		AGB_OAM16[(SNOW_OAM + i) * 4] = 0x02A0;
	}
}
static void icons_load(int page)	//the pictures of a page's tiles (after icons_take)
{
	u8 id[TILES_PAGE];
	icon_pictures(grid_ids(page * TILES_PAGE, TILES_PAGE, id), id);
	memcpy32((u16*)0x05000200 + 14 * 16, icon_colours(), 64);
}
static void icon_at(int k, int x, int y, int pal)	//the tile in cells k at x, y in sprite palette pal
{
	int c = ICON_CELL + k * 36;
	u16 *o = AGB_OAM16 + (96 + k * 4) * 4;
	pal <<= 12;
	o[1] = x | 0x8000;            o[2] = c | pal;          o[0] = y | 0x0400;			//32x32
	o[5] = (x + 32) | 0x8000;     o[6] = (c + 16) | pal;   o[4] = y | 0x8400;			//16x32
	o[9] = x | 0x8000;            o[10] = (c + 24) | pal;  o[8] = (y + 32) | 0x4400;	//32x16
	o[13] = (x + 32) | 0x4000;    o[14] = (c + 32) | pal;  o[12] = (y + 32) | 0x0400;	//16x16
}
static void icons_draw(int sel)		//the page of tile sel, that one in the bright palette
{
	int n = grid_n - sel / TILES_PAGE * TILES_PAGE, k;
	for (k = 0; k < TILES_PAGE; k++)
	{
		icon_at(k, 6 + 60 * (k & 3), k < n ? 10 + 74 * (k >> 2) : 160, k == sel % TILES_PAGE ? 15 : 14);	//(160: off the screen)
	}
}
static void icons_show(int sel)		//the page of tile sel, no tiles having been there
{
	icons_take();
	icons_load(sel / TILES_PAGE);
	waitframe();
	icons_draw(sel);
}
static void icon_light(int sel, int on)		//tile sel of the page that shows in the bright palette, or not
{
	u16 *o = AGB_OAM16 + (96 + sel % TILES_PAGE * 4) * 4;
	int k;
	for (k = 2; k < 16; k += 4)
	{
		o[k] = (o[k] & 0x0FFF) | (on ? 15 : 14) << 12;
	}
}
static void tile_palette(void)		//the palette list of Display, straight from its tile
{
	cls(2);
	scrolll(0);
	chpalette();
	setdarkness(16);
	drawui1();
	scrollr(0);
}
void ui5()
{
	subui(5);
}
void ui6()
{
	subui(6);
}

//Display > Design: the list of designs, with four menu tiles beside it (the second one selected)
//in the colours of the one under the cursor, as are the texts and the title's tile: Up/Down show
//another design at once, A keeps it, B goes back to the one from before.
//The tiles take half a frame to draw: that is done in the first four tiles' cells, which do not show. In the next vblank they
//come into the cells of the other four, and the colours and the texts change with them.
static void draw_design_list(void)
{
	static const u8 shown[4] = { T_SAVE, T_DISPLAY, T_OPTIONS, T_LANG };
	char head[24];
	int k;
	DESIGN_SET(DESIGN_ROW(selected));
	icon_pictures(4, shown);
	while (REG_VCOUNT < 160);
	memcpy32(ICON_VRAM + 4 * ICON_BYTES, ICON_VRAM, 4 * ICON_BYTES);
	for (k = 0; k < 4; k++)
	{
		icon_at(4 + k, 124 + 60 * (k & 1), 24 + 64 * (k >> 1), k == 1 ? 15 : 14);
	}
	loadfontpal();
	memcpy32((u16*)0x05000200 + 14 * 16, icon_colours(), 64);
	cls(2);
	strcpy(head, L->design);
	for (k = 0; head[k] != ':'; k++);	//("Design: " in every language)
	head[k] = 0;
	title3(" # ", head);
	for (k = 0; k < DESIGN_COUNT - !white_seen; k++)
	{
		chipline(35 + k, design_names[DESIGN_ROW(k)], selected == k);
	}
}
void designset(void)
{
	int key, t = 0, from = DESIGN_ROW(DESIGN_NOW < DESIGN_COUNT ? DESIGN_NOW : 0), count = DESIGN_COUNT - !white_seen;
	setdarkness(16);		//black behind the list, also while a preview of the game was fading
	icons_take();
	selected = from;
	draw_design_list();
	oldkey = ~REG_P1;		//reset key input
	do {
		snow_fall(t++);
		key = getmenuinput(0);
		if (key & (UP + DOWN))
		{
			selected = (selected + (key & UP ? count - 1 : 1)) % count;
			draw_design_list();
			waitframe();	//(does not wait: the vblank it has come to is this one, and getmenuinput waits for the next)
			if (DESIGN_NOW < DESIGN_WHITE)
			{
				snow_none();
			}
		}
	} while (!(key & (A_BTN + B_BTN + R_BTN + L_BTN)));
	if (!(key & A_BTN))
	{
		selected = from;
		draw_design_list();
	}
	icons_hide();
	if ((g_satoru_border & 3) == 3)
		satoru_border_load();	//the Satoru border, if it shows: the design's own
	while (key & (B_BTN + L_BTN + R_BTN))
	{
		waitframe();		//(polling REG_P1 too fast seems to cause problems)
		key = ~REG_P1;
	}
}

//The icon menu's title picture, one for each design (titles.bin): 240x128 in 120 sprites
//of 16x16, in 4 palettes no game uses. 72 of them are in the tiles' cells, the others behind the flakes' cells, where the
//game's sprite tiles are put back here, as icons_hide does it with the rest. It fades in and sparks flash up on it, until a
//key is pressed.
#define TITLE_FIRST 72
#define TITLE_AT (TILES_PAGE * ICON_BYTES + 0x300)	//(behind ICON_KEEP and the flakes)
#define TITLE_BYTES ((120 - TITLE_FIRST) * 128)
#define TITLE_PAL 9
#define TITLE_SPARKS 8
static void title_colours(const u16 *c, int fade)	//fade: 0 (black, the white design: white) to 16
{
	u16 *p = (u16*)0x05000200 + TITLE_PAL * 16;
	int i, k, from = DESIGN_NOW == DESIGN_WHITE ? 31 : 0;
	for (i = 0; i < 64; i++)
	{
		int v = 0;
		if (i & 15)
		{
			for (k = 0; k < 15; k += 5)
			{
				v |= (from + (((*c >> k & 31) - from) * fade >> 4)) << k;
			}
			c++;
		}
		p[i] = v;
	}
}
static void title_show(void)
{
	extern const u8 titles_bin[];
	static const u32 spark[SNOW_BYTES / 4] = {
		0x00000000, 0x00000000, 0x0000E000, 0x000EFE00, 0x0000E000, 0, 0, 0,
		0x00000000, 0x0000E000, 0x0000F000, 0x00EFFFE0, 0x0000F000, 0x0000E000, 0, 0,
		0x0000E000, 0x0000F000, 0x00E0F0E0, 0x0EFFFFFE, 0x00E0F0E0, 0x0000F000, 0x0000E000, 0 };
	static const u8 size[4] = { 0, 1, 2, 1 };
	const u8 *b = titles_bin + ((const u32*)titles_bin)[DESIGN_NOW < DESIGN_XMAS ? DESIGN_NOW : 0], *pal = b + 120;
	u16 *o = AGB_OAM16 + TITLE_SPARKS * 4;	//(the sparks' sprites are in front)
	int t, i;
	icons_take();
	cls(1);
	LZ77UnCompVram(b + 156, (u16*)ICON_VRAM);
	LZ77UnCompVram(b + 156 + *(const u32*)(b + 152), (u16*)(ICON_VRAM + TITLE_AT));
	memcpy32(SNOW_VRAM, spark, SNOW_BYTES);
	waitframe();
	title_colours((const u16*)b, 0);
	for (i = 0; i < 120; i++, o += 4)
	{
		o[1] = 16 * (i % 15) | 0x4000;
		o[2] = (ICON_CELL + i * 4 + (i < TITLE_FIRST ? 0 : TITLE_AT / 32 - TITLE_FIRST * 4)) | (TITLE_PAL + (pal[i >> 2] >> (i & 3) * 2 & 3)) << 12;
		o[0] = (16 + 16 * (i / 15)) | 0x0400;
	}
	for (t = 0; ; t++)
	{
		u32 before = oldkey;
		if (t <= 32)
		{
			title_colours((const u16*)b, t >> 1);
		}
		for (i = 0; t > 32 && i < TITLE_SPARKS; i++)
		{
			int s = t + i * 37, k = s >> 2 & 31, n = (s >> 7) * 5 + i;	//another place each time
			o = AGB_OAM16 + i * 4;
			o[1] = (n * 97 + 13) % 230;
			o[2] = (SNOW_CELL + size[k & 3]) | (TITLE_PAL + 3) << 12;
			o[0] = k > 3 ? 0x02A0 : (18 + (n * 57 + 5) % 116) | 0x0400;
		}
		getmenuinput(0);
		if (oldkey & ~before)
		{
			break;
		}
	}
	icons_blank();
	memcpy32(ICON_VRAM + TITLE_AT, (u8*)0x06000000 + TITLE_AT, TITLE_BYTES);
	memset32((u16*)0x05000200 + TITLE_PAL * 16, 0, 128);
}
//The Christmas design's picture, in place of the tiles until a key is pressed: "Merry Christmas" with snow on it, a tree whose lights blink with the music, a snowman and presents
//(tools/menuicons/make_xmas.py), falling snow, two lines in the menu's language, and Jingle Bells (James Pierpont, 1857) on
//the GB's own four channels. The game's sound registers are kept meanwhile and put back (state.s)
extern const u8 xmas_bin[], xmaspal_bin[];
void SaveSound(u8 *io);
void LoadSound(u8 *io);
#define SNDREG(a) (*(vu8*)(0x04000000 + (a)))	//(by the byte, as the GB)
#define JB_EIGHTH 10			//frames
enum { nZ, nD4, nDs4, nE4, nF4, nFs4, nG4, nGs4, nA4, nAs4, nB4, nC5, nCs5, nD5, nDs5, nE5, nF5, nFs5, nG5, nGs5, nA5, nAs5, nB5, nC6, nCs6, nD6, nDs6, nE6 };
static const u16 jb_freq[] = { 0, 1602, 1627, 1650, 1673, 1694, 1714, 1732, 1750, 1767, 1783, 1798, 1812, 1825, 1837, 1849, 1860,
	1871, 1881, 1890, 1899, 1907, 1915, 1923, 1930, 1936, 1943, 1949 };	//(channel 3 sounds an octave lower)
//each voice: note, eighths; 0, 0 is the end. The chorus, then a verse, 16 bars each
static const u8 jb_melody[] = {
	nB5,2,nB5,2,nB5,4, nB5,2,nB5,2,nB5,4, nB5,2,nD6,2,nG5,3,nA5,1, nB5,8,
	nC6,2,nC6,2,nC6,3,nC6,1, nC6,2,nB5,2,nB5,2,nB5,1,nB5,1, nB5,2,nA5,2,nA5,2,nB5,2, nA5,4,nD6,4,
	nB5,2,nB5,2,nB5,4, nB5,2,nB5,2,nB5,4, nB5,2,nD6,2,nG5,3,nA5,1, nB5,8,
	nC6,2,nC6,2,nC6,3,nC6,1, nC6,2,nB5,2,nB5,2,nB5,1,nB5,1, nD6,2,nD6,2,nC6,2,nA5,2, nG5,8,
	nD5,2,nB5,2,nA5,2,nG5,2, nD5,6,nD5,1,nD5,1, nD5,2,nB5,2,nA5,2,nG5,2, nE5,8,
	nE5,2,nC6,2,nB5,2,nA5,2, nFs5,8, nD6,2,nD6,2,nC6,2,nA5,2, nB5,8,
	nD5,2,nB5,2,nA5,2,nG5,2, nD5,8, nD5,2,nB5,2,nA5,2,nG5,2, nE5,6,nE5,2,
	nE5,2,nC6,2,nB5,2,nA5,2, nD6,2,nD6,2,nD6,2,nD6,2, nE6,2,nD6,2,nC6,2,nA5,2, nG5,4,nD6,4, 0,0 };
static const u8 jb_second[] = {
	nG5,2,nG5,2,nG5,4, nG5,2,nG5,2,nG5,4, nG5,2,nB5,2,nD5,3,nFs5,1, nG5,4,nD5,4,
	nE5,2,nE5,2,nE5,3,nE5,1, nE5,2,nD5,2,nD5,2,nD5,1,nD5,1, nCs5,2,nCs5,2,nCs5,2,nCs5,2, nFs5,4,nFs5,4,
	nG5,2,nG5,2,nG5,4, nG5,2,nG5,2,nG5,4, nG5,2,nB5,2,nD5,3,nFs5,1, nG5,4,nD5,4,
	nE5,2,nE5,2,nE5,3,nE5,1, nE5,2,nD5,2,nD5,2,nD5,1,nD5,1, nFs5,2,nFs5,2,nFs5,2,nFs5,2, nB4,8,
	nZ,2,nB4,2,nZ,2,nD5,2, nZ,2,nB4,2,nZ,2,nB4,2, nZ,2,nB4,2,nZ,2,nD5,2, nZ,2,nC5,2,nZ,2,nG4,2,
	nZ,2,nC5,2,nZ,2,nE5,2, nZ,2,nC5,2,nZ,2,nA4,2, nZ,2,nFs5,2,nZ,2,nFs5,2, nZ,2,nD5,2,nZ,2,nG5,2,
	nZ,2,nB4,2,nZ,2,nD5,2, nZ,2,nB4,2,nZ,2,nB4,2, nZ,2,nB4,2,nZ,2,nD5,2, nZ,2,nC5,2,nZ,2,nG4,2,
	nZ,2,nC5,2,nZ,2,nE5,2, nZ,2,nFs5,2,nZ,2,nA5,2, nZ,2,nFs5,2,nZ,2,nFs5,2, nB4,4,nFs5,4, 0,0 };
#define JB_BAR(a,b) a,2,nZ,2,b,2,nZ,2
static const u8 jb_bass[] = {
	JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nC5,nG4), JB_BAR(nG4,nD4), JB_BAR(nA4,nE4), JB_BAR(nD4,nFs4),
	JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nC5,nG4), JB_BAR(nG4,nD4), JB_BAR(nD4,nA4), nG4,2,nD4,2,nG4,2,nZ,2,
	JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nC5,nG4), JB_BAR(nA4,nE4), JB_BAR(nD4,nA4), JB_BAR(nD4,nFs4), JB_BAR(nG4,nD4),
	JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nG4,nD4), JB_BAR(nC5,nG4), JB_BAR(nA4,nE4), JB_BAR(nD4,nA4), JB_BAR(nD4,nFs4), JB_BAR(nG4,nD4), 0,0 };
static const u8 *const jb_voice[3] = { jb_melody, jb_second, jb_bass };

static void jingle_note(int v, int note, int eighths)	//voice v goes on with that note (0: none)
{
	int x = jb_freq[note];
	if (v == 0)
	{
		SNDREG(0x60) = 8;
		SNDREG(0x62) = 0x80;
		SNDREG(0x63) = 0xB0 | (eighths > 2 ? 6 : 3);	//a bell: loud at once, and it falls
		SNDREG(0x64) = x;
		SNDREG(0x65) = x >> 8 | 0x80;
	}
	else if (v == 1)
	{
		SNDREG(0x68) = 0x40;
		SNDREG(0x69) = note ? 0x70 | (eighths > 2 ? 5 : 3) : 0;
		SNDREG(0x6C) = x;
		SNDREG(0x6D) = x >> 8 | 0x80;
	}
	else
	{
		SNDREG(0x73) = note ? 0x20 : 0;
		SNDREG(0x74) = x;
		SNDREG(0x75) = x >> 8 | 0x80;
	}
}
static int greeting_run(u32 unused)
{
	static const u8 wave[16] __attribute__((aligned(4))) = { 0x01, 0x23, 0x45, 0x67, 0x89, 0xAB, 0xCD, 0xEF, 0xFE, 0xDC, 0xBA, 0x98, 0x76, 0x54, 0x32, 0x10 };
	static const struct { u8 x, y; u16 size, cell; } part[] = {	//xmas.bin's sprites (size: bits 14, 15 of OAM's first halfword, >> 8, and of its second)
		{ 8, 6, 0x40C0, 0 }, { 72, 6, 0x40C0, 32 }, { 136, 6, 0x40C0, 64 }, { 200, 6, 0x0080, 96 },
		{ 8, 38, 0x4080, 112 }, { 40, 38, 0x4080, 120 }, { 72, 38, 0x4080, 128 }, { 104, 38, 0x4080, 136 }, { 136, 38, 0x4080, 144 },
		{ 168, 38, 0x4080, 152 }, { 200, 38, 0x4080, 160 },
		{ 88, 56, 0x00C0, 168 }, { 44, 88, 0x0080, 232 }, { 184, 104, 0x4080, 248 }, { 154, 104, 0x4080, 256 } };
	const u16 *lights = (const u16*)xmaspal_bin + 16 + 10;
	u8 saved[64], ours[64];
	const u8 *at[3];
	int left[3] = { 1, 1, 1 }, t, i;

	icons_take();
	LZ77UnCompVram(xmas_bin, (u16*)ICON_VRAM);	//(264 tiles)
	memcpy32((u16*)0x05000200 + 14 * 16, xmaspal_bin, 64);
	cls(1);
	for (i = 0; i < 2; i++)
	{
		drawtextat(16 + i, (30 - strlen(L->greeting[i])) / 2, L->greeting[i], !i);
	}
	for (i = 0; i < ARRSIZE(part); i++)
	{
		u16 *o = AGB_OAM16 + (96 + i) * 4;
		o[1] = part[i].x | (part[i].size & 0xFF) << 8;
		o[2] = (ICON_CELL + part[i].cell) | (part[i].cell < 168 ? 14 : 15) << 12;
		o[0] = part[i].y | 0x0400 | (part[i].size & 0xFF00);
	}

	REG_SGCNT0_L = ui_sound;	//(ui has the sound off: not into what is kept)
	SaveSound(saved);
	REG_SGCNT0_L = 0;
	memset(ours, 0, 64);
	ours[0x1A] = ours[0x26] = 0x80;
	memcpy(ours + 0x30, wave, 16);
	LoadSound(ours);
	SNDREG(0x70) = 0;		//channel 3 plays the other bank of its wave (sound.s _FF1AW)
	memcpy32((u32*)0x04000090, wave, 16);
	SNDREG(0x70) = 0xC0;
	SNDREG(0x80) = 0x66;
	SNDREG(0x81) = 0xFF;
	memcpy(at, jb_voice, sizeof(at));

	oldkey = ~REG_P1;		//the keys that opened the menu do not count
	for (t = 0; ; t++)
	{
		u32 before = oldkey;
		int beat = t / (2 * JB_EIGHTH);
		for (i = 0; i < 3; i++)
		{
			if (--left[i] == 0)
			{
				if (!at[i][1])
				{
					at[i] = jb_voice[i];
				}
				jingle_note(i, at[i][0], at[i][1]);
				left[i] = at[i][1] * JB_EIGHTH;
				at[i] += 2;
			}
		}
		if (t % JB_EIGHTH == 0)		//sleigh bells, louder on the quarters
		{
			SNDREG(0x79) = t % (2 * JB_EIGHTH) ? 0x31 : 0x61;
			SNDREG(0x7C) = 0x10;
			SNDREG(0x7D) = 0x80;
		}
		for (i = 0; i < 4; i++)		//two colours of lights on, two dark, in turn
		{
			((u16*)0x05000200)[15 * 16 + 10 + i] = (i ^ beat) & 1 ? lights[i] >> 2 & 0x1CE7 : lights[i];
		}
		if (t == 150)
		{
			drawtextat(19, (30 - strlen(L->greeting[2])) / 2, L->greeting[2], 0);
		}
		snow_fall(t);
		getmenuinput(0);
		if (oldkey & ~before)
		{
			break;
		}
	}
	REG_SGCNT0_L = 0;
	LoadSound(saved);
	REG_SGCNT0_L = 0;		//(until the menu closes)
	icons_blank();
	return 0;
}
static void __attribute__((noinline)) title_picture(void)	//the caller puts the tiles back. (Not in ui(): see tile_step)
{
	if (DESIGN_NOW == DESIGN_XMAS)
	{
		menu_stack(greeting_run, 0);
	}
	else
	{
		title_show();
	}
}
//Tile sel is the selected one now. getmenuinput has waited for the vblank: this has to be done before the screen comes to
//it. (All was cleared and drawn again here, too late for the header's time and, on a slow cart, the upper tiles.) Not in
//ui(): below it the stack is deepest, a state saved from the menu
static void __attribute__((noinline)) tile_step(int sel)
{
	int was=selected;
	selected=sel;
	main_ui_selection=sel;
	if(sel/TILES_PAGE==was/TILES_PAGE) {
		icon_light(was,0);
		icon_light(sel,1);
		tile_name(was,0);
		tile_name(sel,1);
	} else {
		icons_draw(sel);
		icons_load(sel/TILES_PAGE);
		tile_names();
	}
}

void ui()
{
	int key,tm0cnt;
	int mb=(u32)textstart<0x8000000;
	int savesuccess=1;
	int usefade=1;
	int snow=0;
	int turns=0, pend=0;	//L and R in turn; frames until L or R closes

#if DS_BACKGROUND
	ds_menu(0);				//as soon as the first tile is to be seen all of the cart RAM is on the SD card
#endif
	main_ui_selection = 0;
	ui_border_visible |= 1;			//(the full screen is not set up again meanwhile)
	full_leave();				//full screen: the menu shows on the GBA tiles (fullscreen.s)
	make_ui_visible();

	autoA=joycfg&A_BTN?0:1;
	autoA|=joycfg&(A_BTN<<16)?0:2;
	autoB=joycfg&B_BTN?0:1;
	autoB|=joycfg&(B_BTN<<16)?0:2;

	FPSValue=0;					//Stop FPS meter

	ui_sound=REG_SGCNT0_L|0x10000;
	REG_SGCNT0_L=0;				//stop sound (GB)
	tm0cnt=REG_TM0CNT;
	REG_TM0CNT=0;				//stop sound (directsound)

#if MOVIEPLAYER
	if (usinggbamp)
	{
		if(g_cartflags&2 && g_rammask!=0)
		{
			ui_x=0;
			move_ui();
			cls(3);
			drawtext(9,"         Saving...",0);
			usefade=0;
			setdarkness(7);
			save_sram_CF(SramName);	
		}
	}
#endif
	selected=0;
	main_ui_selection = selected;
	drawui1();
	if (usefade)
	{
		scrollr(1);
		drawui1();			//(the selected name's highlight: only on the page on screen)
		/*
		for(i=0;i<8;i++)
		{
			setdarkness(i);		//Darken game screen
			ui_x=224-i*32;
			move_ui_wait();
		}
		*/
	}
#if SLOW_ROM_CART
#if DS_BACKGROUND
	int told = ds_menu(1);
#else
	int told = ds_all(DS_MENU);	//(as long as the cart RAM is live yet)
#endif
	if (told)
		drawui1();
#endif
#if CARTSRAM
	u32 work[2], now = frametotal;
	autosave_work(work, 0);
	savesuccess=(sram_unpacked & 4) || backup_gb_sram(1);
#endif
	if (!savesuccess)
	{
		drawui1();
		ui_x=0;
		move_ui();
	}
#if FLASHCART
	if (batteryless_save(1, 9))		//asks before writing the flash copy
		drawui1();
#endif
#if SLOW_ROM_CART
	if (!(told & 2) && ds_all(DS_MENU))
		drawui1();
#endif
	

	oldkey=~REG_P1;			//reset key input
	icons_show(selected);
	do {
		int sel=selected;
		int shoulder;
		snow_fall(snow++);
		drawclock();
		key=getmenuinput(0);
		shoulder=key&(L_BTN+R_BTN);		//L or R closes the menu a third of a second later, unless
		if((oldkey&(L_BTN+R_BTN))!=L_BTN+R_BTN) {	//the other follows (L and R together: at once)
			key&=~(L_BTN+R_BTN);
			if(key) {
				turns=pend=0;
			} else if(shoulder) {
				turns=shoulder==((turns&1)?L_BTN:R_BTN) ? turns+1 : shoulder==R_BTN;
				pend=20;
			}
			if(turns==8) {
				turns=pend=0;
				rtc|=4;		//white_seen
				title_picture();
				drawui1();
				icons_show(selected);
			} else if(pend && --pend==0) {
				key=R_BTN;
			}
		}
		if(key&RIGHT) sel=(sel+1)%grid_n;		//on to the next page after a row's last tile
		if(key&LEFT) sel=(sel+grid_n-1)%grid_n;
		if(key&(UP+DOWN)) {				//the tile above or below, if there is one
			int t=sel%TILES_PAGE<4 ? sel+4 : sel-4;
			if(t<grid_n) sel=t;
		}
		if(sel!=selected) tile_step(sel);
		if(key&(A_BTN)) {
			fptr fn=grid_at(selected)->fn;
			if(fn==langset) {			//(stays on the page: its names change)
				fn();
				drawui1();
			} else {
				icons_hide();
				fn();
				selected=main_ui_selection;
				if (mb != ((u32)textstart<0x8000000))
				{
					mb=1;
					selected=0;
					main_ui_selection=selected;
				}
				drawui1();
				icons_show(selected);
			}
		}
	} while(!(key&(B_BTN+R_BTN+L_BTN)));
	icons_hide();
#if CARTSRAM
	if (sram_unpacked & 4)		//the game is in the middle of saving (sram.c ui_wait): its cart RAM stays as it is
	{
		sram_unpacked &= ~4;
	}
	else if (get_sram_owner()==0 && (!(sram_unpacked & 2) || backup_gb_sram(2)))	//no room for the game's cart RAM, and still
	{							//none: it stays as it is, the packed one is older
		get_saved_sram();
	}
	if (frametotal == now)
	{
		autosave_work(work, 1);		//(the same game goes on)
		if (!savesuccess)
		{
			autosave_went_on();
		}
	}
#if !defined(EZFLASH_OMEGA_BUILD) || EZFLASH_DE_BUILD
	writeconfig();			//save any changes
#endif
#endif
#if FLASHCART
	batteryless_save(1, 9);
#endif
#if SLOW_ROM_CART
	ds_all(DS_MENU);
#endif
	scrolll(2);
	/*
	for(i=1;i<9;i++)
	{
		setdarkness(8-i);	//Lighten screen
		ui_x=i*32;
		move_ui_wait();
	}
	*/
	while(key&(B_BTN)) {
		waitframe();		//(polling REG_P1 too fast seems to cause problems)
		key=~REG_P1;
	}
	REG_SGCNT0_L=ui_sound;	//resume sound (GB)
	ui_sound=0;
	REG_TM0CNT=tm0cnt;		//resume sound (directsound)
	cls(3);
	make_ui_invisible();
	main_ui_selection = -1;
}

//Display settings: the menu background is black; after a change (palette, gamma, colours, ...)
//the game fades in for 2 seconds to show the result, then fades back to black. Called once per
//frame (getmenuinput waits a frame); *show counts the frames left.
#define PREVIEW_FRAMES 120
static void display_preview(int *show)
{
	int d = darkness & 0x7F;
	if (*show > 0)
	{
		(*show)--;
		d -= 2;
		if (d < 0) d = 0;
	}
	else
	{
		d += 2;
		if (d > 16) d = 16;
	}
	setdarkness(d);
}

void subui(int menunr)
{
	int key, oldsel, show = 0;

	selected=0;
	drawuiX[menunr]();
	scrolll(0);
	oldkey=~REG_P1;			//reset key input
	do {
		oldsel=selected;
		key=getmenuinput(MENUXITEMS[menunr]);
		if(key&(LEFT+RIGHT)) {
			selected=oldsel;
			if(menu_step(menunr,oldsel,key))
				show=PREVIEW_FRAMES;
		}
		if(key&(A_BTN)) {
			oldsel=selected;
			fnlistX[menunr][selected]();
			selected=oldsel;
			show=(menunr==3 && oldsel==8) ? 0 : PREVIEW_FRAMES;	//(a design changes nothing in the game)
		}
		if(menunr==3) display_preview(&show);
		if(key&(A_BTN+UP+DOWN+LEFT+RIGHT+L_BTN+R_BTN)) {
			drawuiX[menunr]();
		}
	} while(!(key&(B_BTN+R_BTN+L_BTN)));
	drawui1();
	scrollr(0);
	while(key&(B_BTN+L_BTN+R_BTN)) {
		waitframe();		//(polling REG_P1 too fast seems to cause problems)
		key=~REG_P1;
	}
}

void ui2()
{
	subui(2);
}
void ui3()
{
	subui(3);			//the game shows for a while after each change (display_preview)
	setdarkness(16);
}
void ui4()
{
	subui(4);
}


int text(int row,char *str) {
	drawtext(row+7,str,selected==row);
	return row+1;
}
int text2(int row,char *str) {
	chipline(35+row+2,str,selected==row);
	return row+1;
}


//trying to avoid using sprintf...  (takes up almost 3k!)
void strmerge(char *dst,char *src1,char *src2)
{
	if(dst!=src1)
		strcpy(dst,src1);
	strcat(dst,src2);
}

char *const brightxt[]={"I","II","III","IIII","IIIII"};
char *const hostname[]={"?","Prot","GBA","GBP","NDS"};
char *const ctrltxt[]={"1P","2P","Link2P","Link3P","Link4P"};
char *const bordtxt[]={"Black","Grey","Blue","None"};
char *const paltxt[]=
{
"Pea Soup",
"Grayscale",
"Multi 1",
"Multi 2",
"Zelda.",
"Metroid",
"Adventure Island",
"Adventure Island 2",
"Balloon Kid",
"Batman",
"Batman Joker",
"Bionic Commando",
"Castlevania Adv.",
"Dr. Mario",
"Kirby",
"Donkey Kong Land",
"Yellow",
"SGB 1A",
"SGB 1B",
"SGB 1C",
"SGB 1D",
"SGB 1E",
"SGB 1F",
"SGB 1G",
"SGB 1H",
"SGB 2A",
"SGB 2B",
"SGB 2C",
"SGB 2D",
"SGB 2E",
"SGB 2F",
"SGB 2G",
"SGB 2H",
"SGB 3A",
"SGB 3B",
"SGB 3C",
"SGB 3D",
"SGB 3E",
"SGB 3F",
"SGB 3G",
"SGB 3H",
"SGB 4A",
"SGB 4B",
"SGB 4C",
"SGB 4D",
"SGB 4E",
"SGB 4F",
"SGB 4G",
"SGB 4H",
"Balloon Kid GBC",
"Tetris",
"Alleyway",
"Mario's Picross",
"Space Invaders",
"X",
"Pocket Camera",
"Radar Mission",
"Pokemon Blue",
"Kaeru no Tame ni",
"Pokemon Red",
"Pokemon Green",
"Dr. Mario GBC",
"Pinocchio",
"Mole Mania",
"G. and W. Gallery",
"Yoshi",
"Donkey Kong",
"Kirby's Pinball",
"Super Mario Land",
"Pocket Bomberman",
"Kid Icarus",
"Golf",
"Dynablaster",
"Battletoads",
"Wario Blast",
"Tetris Attack",
"Yoshi's Cookie",
"Qix",
"Wario Land",
"DK Land GBC",
"Soccer",
"Baseball",
"Kirby's Dream Land",
"Super Mario Land 2",
"Wave Race",
"Donkey Kong Land 2",
"Killer Instinct",
"Mystic Quest",
"Mega Man",
"Link's Awakening",
"Star Wars",
"Metroid II",
"Wario Land II",
"Pac-in-Time"
};
//char *const dmamodetxt[]={"Buffered", "Direct to VRAM", "WayForward"};

char *const palnumtxt[]={"0","1","2","3"};
EWRAM_BSS u8 fs_rate;	//full screen: 0 auto (every 2nd frame, every 4th while behind), else every fs_rate-th frame (fullscreen.s)
EWRAM_BSS u8 fs_linepal_off;	//full screen: 1 = no per-line palettes (fullscreen.s fs_palrec)
//The menu's design (Display > Design): the colours of the icon tiles, texts, menu tiles and the 3D
//logo, 160 bytes each in designs.bin (tools/menuicons/make_designs.py, same order as the names)
extern const u8 designs_bin[];
const char *const design_names[DESIGN_COUNT] = {"Satoru", "Berry", "Indigo", "Glacier", "Arctic", "Lime", "Sunset", "Onyx", "Gold", "Classic", "Easteregg", "Christmas"};
const u8 *design_colours(void)	//icon palettes (64 bytes), font palettes (64), 3D logo palette (32)
{
	int d = DESIGN_NOW;
	return designs_bin + (d < DESIGN_COUNT ? d : 0) * 160;
}
const char *const fsratetxt[] = {"Auto", "60", rate_30, "20", "15"};
EWRAM_BSS u8 stretchmode;	//screen: 0 normal, 1 full screen, 2 full screen 4:3, 3 full screen 10:9 (fullscreen.s)
EWRAM_BSS u8 colorcorrect;	//GBC colours as the GBC's LCD shows them: 0 off, 1 on (redo all), 2 on

#if SPEEDHACKS_OLD
char *const hacknames[]={"jr nz","jr z", "jr nc", "jr c"};
#endif

//The text columns of the names of a row's n tiles (up to 4): each centred under its
//picture (60 pixels apart, 7.5 characters), then moved apart so that a space stays between two
//and the last ends in column 28 (drawtext shows 29).
static void tile_cols(const u8 *id, int n, int *col)
{
	int k, len[4], end;
	for (k = 0; k < 4; k++)
	{
		len[k] = k < n ? strlen(L->tile[id[k]]) : 0;
		col[k] = (60 * k + 30 - 4 * len[k]) / 8;
		if (k && col[k] < col[k - 1] + len[k - 1] + 1)
		{
			col[k] = col[k - 1] + len[k - 1] + 1;
		}
	}
	for (k = 3, end = 29; k >= 0; k--)
	{
		if (col[k] + len[k] > end)
		{
			col[k] = end - len[k];
		}
		end = col[k] - 1;
	}
	for (k = 0, end = 0; k < 4; k++)	//(names too long for that: without the spaces)
	{
		if (col[k] < end)
		{
			col[k] = end;
		}
		end = col[k] + len[k];
	}
}

#if SLOW_ROM_CART
const char satoru_version[24] = VERSION_PAD "Satoru " VERSION;
#endif

void draw_menu_header(void)	//the menus' first line (drawui1, the ROM menu's drawmenu in main.c)
{
	strcpy(str, SATORU_VERSION);
	strcat(str, L->on);
	strcat(str, hostname[(u32)gbaversion]);
	drawtext(0, str, -1);
}

#define TILE_ROW(k) (8 + 9 * ((k) >> 2 & 1))	//the text row of the name of the page's tile k
static void tile_lit(int row, int col, const char *s)		//the selected tile's name, in the highlight colour
{
	for (; *s; s++)
	{
		drawtile(row, col++, *s, 1);
	}
}
static void tile_name(int sel, int on)		//tile sel's name on the page that shows, as the selected one's or not
{
	u8 id[4];
	int col[4], n = grid_ids(sel & ~3, 4, id);
	const char *s = L->tile[id[sel & 3]];
	tile_cols(id, n, col);
	if (on)
	{
		tile_lit(TILE_ROW(sel), col[sel & 3], s);
	}
	else
	{
		drawtextat(TILE_ROW(sel), col[sel & 3], s, 0);
	}
}
static void tile_names(void)		//the names of the page's tiles, the page
{
	u8 id[TILES_PAGE];
	int all = grid_n, page = main_ui_selection / TILES_PAGE, n = grid_ids(page * TILES_PAGE, TILES_PAGE, id), i;
	for (i = 0; i < TILES_PAGE; i += 4)		//a row of names as one line of text (it reaches
	{						//the screen also while the page scrolls in)
		int k, col[4], lit = main_ui_selection - page * TILES_PAGE - i;
		tile_cols(id + i, n - i, col);
		memset(str, ' ', 29);
		str[29] = 0;
		for (k = 0; k < 4 && i + k < n; k++)
		{
			const char *s = L->tile[id[i + k]];
			memcpy(str + col[k], s, strlen(s));
		}
		drawtext(TILE_ROW(i), str, -1);
		if (lit >= 0 && lit < 4)
		{
			tile_lit(TILE_ROW(i), col[lit], L->tile[id[i + lit]]);
		}
	}
	if (all > TILES_PAGE)
	{
		drawtile(19, 13, '<', 0);
		drawtile(19, 14, '1' + page, 1);
		drawtile(19, 15, '/', 0);
		drawtile(19, 16, '0' + (all + TILES_PAGE - 1) / TILES_PAGE, 0);
		drawtile(19, 17, '>', 0);
	}
}

void drawui1()	//the icon menu's text: the header with the time, the names of the page's tiles, the page
{
	cls(1);
	if (main_ui_selection == -1)
	{
		return;
	}
	draw_menu_header();
	drawclock();		//(not a frame later)
	tile_names();
}

void drawui5()
{
	int row=0;
	cls(2);
	title2(" [ ",L->buttons);
	print_2(L->bauto,L->onoff[autoB]);
	print_2(L->aauto,L->onoff[autoA]);
	print_2(L->swapab,L->onoff[(joycfg>>10)&1]);
	print_2(L->menukey,(joycfg&0x800)?"L+Select":"L+R");
}

//GB mode: which Game Boy a game runs on (request_gb_type; from the game's next start), and whether a
//GBC game is told it runs on a GBA
static const u8 gbmode_order[3] = { 0, 2, 1 };	//Classic (GB), Color (GBC before SGB), Super Game Boy (SGB before GBC)
static int gbmode_now(void)
{
	return request_gb_type == 0 ? 0 : request_gb_type == 1 ? 2 : 1;	//(3, GBC+SGB of older configs: Color)
}
void gbmodeset()
{
	request_gb_type = gbmode_order[(gbmode_now() + 1) % 3];
}
void drawui6()
{
	static const char *const names[3] = { "Gameboy Classic", "Gameboy Color", "Super Game Boy" };
	int row=0;
	cls(2);
	title2(" % ",L->gbmode);
	static const char *const order[3] = { "GB", "GBC > SGB > GB", "SGB > GBC > GB" };	//(cart.s: what a game
	print_2(L->gbmodeline,names[gbmode_now()]);			//does not support falls back to the next)
	print_2(L->identgba,L->yesno[request_gba_mode]);
	strcpy(str, " ");				//a line of plain text, no entry: the order a game's mode is taken in
	strcat(str, L->gborder);
	strcat(str, order[gbmode_now()]);
	drawtext(35+2+3, str, 0);
}

void drawui2()
{
	int row=0;
	cls(2);
	title2(" $ ",L->other);
	print_2(L->vsync,L->vsyncv[novblankwait]);
	print_2(L->fps,L->onoff[fpsenabled]);
	print_2(L->autosleep,L->sleepv[stime]);
	print_2(L->autoload,L->onoff[autostate&1]);
	print_2(L->askload,L->onoff[!(autostate&LOAD_UNASKED)]);
	print_2(L->autosave,L->onoff[!(autostate&AUTOSAVE_OFF)]);
	print_2(L->sgbborder,L->onoff[auto_border]);
	if (autostate & AUTOSAVE_OFF)		//lines of plain text, no entries: what that means
	{
		int i;
		for (i = 0; i < 4; i++)
		{
			drawtext(35+2+row+1+i, L->autosaveoff[i], 0);
		}
	}
}

void drawui3()
{
	int row=0;
	cls(2);
	title3(" # ",L->display);
	{
		char name[24];
		print_2(L->palette,palette_name(palettebank,name));
	}
	print_2(L->gamma,brightxt[gammavalue]);
	print_2(L->gbccolors,L->colorv[colorcorrect!=0]);
	print_2(L->screen,L->screenv[stretchmode]);
	print_2(L->fsrate,fsratetxt[fs_rate]);
	print_2(L->fslinepal,L->onoff[!fs_linepal_off]);
	print_2(L->sgbpalnum,palnumtxt[sgb_palette_number]);
	print_2(L->satoruborder,g_satoru_border&1 ? palnumtxt[BORDER_NOW+1] : L->onoff[0]);
	print_2(L->design,design_names[DESIGN_NOW < DESIGN_COUNT ? DESIGN_NOW : 0]);
}

void drawui4()
{
	int row=0;
	cls(2);
	/////////////0123456789ABCDEF0123456789ABCD
	title2(" ] ",L->speed);
#if SPEEDHACKS_OLD
	if (g_hackflags==0)
	{
		print_2_1("Autodetect Speed Hack");
	}
	else
	{
		print_2("Speed Hack: ",hacknames[(g_hackflags-2)&3]);
	}
#endif
	print_2(L->dblspeed,L->clockv[doubletimer==1]);
	print_2(L->lcdhack,L->lcdv[g_lcdhack]);
	print_2(L->ewram,L->ewramv[fast_ewram]);
	print_2(L->romspeed,L->ewramv[rom_fast()]);
    // Maybe we should add an option here for our HDMA experiment
//	print_2("DMA Mode: ", dmamodetxt[_dmamode]);
}


void drawclock()	//the time at the right of the menu's header line, after the header (drawui1)
{
#if RTCSUPPORT
	char t[9];
	int timer,n,i,len;

	if(rtc & 1)		//bit 1: not used for the games' clocks (rtc_menu), still shown here
	{
		timer=gettime();
		t[0]=((timer>>4)&3)+'0';		//hours
		t[1]=(timer&15)+'0';
		t[2]=':';
		t[3]=((timer>>12)&15)+'0';		//minutes
		t[4]=((timer>>8)&15)+'0';
		t[5]=':';
		t[6]=((timer>>20)&15)+'0';		//seconds
		t[7]=((timer>>16)&15)+'0';
		//It used to write the whole line, 20 spaces and the time, over the header "Satoru v.. on
		//GBA" (always on the EZ-Flash Omega DE build, and on every cart with a clock). Now only
		//its own columns, ending at column 28: hh:mm:ss where the header leaves room, else hh:mm
		len=strlen(SATORU_VERSION)+strlen(L->on)+strlen(hostname[(u32)gbaversion]);
		n=len<=20 ? 8 : len<=23 ? 5 : 0;
		for(i=0;i<n;i++)
			drawtile(0,29-n+i,t[i],0);
	}
#endif
}

void autoAset()
{
	autoA++;
	joycfg|=A_BTN+(A_BTN<<16);
	if(autoA==1)
		joycfg&=~A_BTN;
	else if(autoA==2)
		joycfg&=~(A_BTN<<16);
	else
		autoA=0;
}

void autoBset()
{
	autoB++;
	joycfg|=B_BTN+(B_BTN<<16);
	if(autoB==1)
		joycfg&=~B_BTN;
	else if(autoB==2)
		joycfg&=~(B_BTN<<16);
	else
		autoB=0;
}

void sleepapply()		//sleeptime from stime (menu, and the setting read at power-on)
{
	if(stime==1)
		sleeptime=60*60*10;			// 10min
	else if(stime==2)
		sleeptime=60*60*30;			// 30min
	else if(stime==3)
		sleeptime=0x7F000000;		// off (360 days)
	else
		sleeptime=60*60*5;			// 5min
}

void sleepset()
{
	stime=(stime+1)&3;
	sleepapply();
}

void speedhack_tempo(void);		//speedhack.c
void vblset()
{
	novblankwait++;
	if(novblankwait>=3)
		novblankwait=0;
	speedhack_tempo();
}

void fpsset()
{
	fpsenabled = (fpsenabled^1)&1;
}

void brightset()
{
	gammavalue++;
	if (gammavalue>4) gammavalue=0;
	g_update_border_palette=1;
	transfer_palette();				//make new palette visible
}

//Cheats (main menu, for a game the cheat tables know: cheats.c): its cheats, a line each with ON or
//OFF; A switches one, Left and Right turn the page (12 lines). A cheat that asks for its value
//shows it instead of ON: A opens it, Up/Down change it by 1, Left/Right by 16, A switches it on.
#define CHEAT_ROWS 12
static const u8 *cheat_at(const cheat_list_t *l, int i)
{
	const u8 *c = l->first;
	while (i-- > 0)
	{
		c = cheat_next(c);
	}
	return c;
}
static char *cheat_num(char *d, int v)		//v in decimal, then a 0
{
	char t[6];
	int k = 0;
	do
	{
		t[k++] = '0' + v % 10;
		v /= 10;
	} while (v);
	while (k)
	{
		*d++ = t[--k];
	}
	*d = 0;
	return d;
}
static void draw_cheats_menu(const cheat_list_t *l, int n, int sel, int msg, int edit)
{
	int r, top = sel / CHEAT_ROWS * CHEAT_ROWS;
	const u8 *c = cheat_at(l, top);
	cls(2);
	title2(" # ", L->cheats[0]);
	for (r = 0; r < CHEAT_ROWS && top + r < n; r++, c = cheat_next(c))
	{
		static const char hex[] = "0123456789ABCDEF";
		const char *name = cheat_name(l, c), *v;
		char val[4];
		int i, vl, value = 0, on = cheat_is_on(c, &value);
		if (cheat_asks(c) && (on || (edit >= 0 && top + r == sel)))
		{
			if (edit >= 0 && top + r == sel)
			{
				value = edit;
			}
			val[0] = hex[value >> 4];
			val[1] = hex[value & 15];
			val[2] = 0;
			v = val;
		}
		else
		{
			v = cheat_asks(c) ? "--" : L->onoff[on];
		}
		vl = strlen(v);
		for (i = 0; i < 27; i++)	//(the chip takes the first two columns)
		{
			str[i] = i >= 2 && *name ? *name++ : ' ';
		}
		str[27 - vl - 1] = ' ';
		strcpy(str + 27 - vl, v);
		chipline(35 + 2 + r, str, top + r == sel);
	}
	strcpy(str, " ");
	strcat(str, L->cheats[msg]);
	if (msg == 3 && n > CHEAT_ROWS)		//" 3/12": the page
	{
		char *e = str + strlen(str);
		*e++ = ' ';
		e = cheat_num(e, top / CHEAT_ROWS + 1);
		*e++ = '/';
		cheat_num(e, (n + CHEAT_ROWS - 1) / CHEAT_ROWS);
		for (e = str; strlen(str) > 29 && *e; e++)	//" 100/100" is one more than fits: a space less in front of "<"
		{
			if (e[0] == ' ' && e[1] == ' ')
			{
				char *p;
				for (p = e; (p[0] = p[1]) != 0; p++);
			}
		}
	}
	drawtext(51, str, -1);
}
static int cheat_msg(int r)		//the line for what cheat_set says
{
	return r > 0 ? 3 : r < 0 ? 5 : 2;
}
static int cheats_menu_run(u32 unused)
{
	(void)unused;
	cheat_list_t l;
	int n = cheat_game(&l), sel = 0, key, msg = 3, edit = -1, rep = 0, changed = 0;
	if (n <= 0)
	{
		return 0;
	}
	draw_cheats_menu(&l, n, sel, msg, edit);
	scrolll(0);
	oldkey = ~REG_P1;
	for (;;)
	{
		const u8 *c;
		key = getmenuinput(0);
		if (oldkey & (UP + DOWN + LEFT + RIGHT))	//held: repeats after a third of a second
		{
			if (++rep > 20 && (rep & 3) == 0)
			{
				key |= oldkey & (UP + DOWN + LEFT + RIGHT);
			}
		}
		else
		{
			rep = 0;
		}
		if ((oldkey & (L_BTN + R_BTN)) == L_BTN + R_BTN)
		{
			break;
		}
		if (!key)
		{
			continue;
		}
		c = cheat_at(&l, sel);
		if (edit >= 0)				//the value of a cheat that asks for it
		{
			if (key & UP) edit = (edit + 1) & 255;
			if (key & DOWN) edit = (edit + 255) & 255;
			if (key & RIGHT) edit = (edit + 16) & 255;
			if (key & LEFT) edit = (edit + 240) & 255;
			if (key & A_BTN)
			{
				msg = cheat_msg(cheat_set(c, 1, edit));
				edit = -1;
				changed = 1;
			}
			else if (key & B_BTN)
			{
				edit = -1;
				msg = 3;
			}
		}
		else
		{
			int value = 0;
			if (key & B_BTN)
			{
				break;
			}
			msg = 3;
			if (key & UP) sel = (sel + n - 1) % n;
			if (key & DOWN) sel = (sel + 1) % n;
			if (key & RIGHT) sel = sel + CHEAT_ROWS < n ? sel + CHEAT_ROWS : n - 1;
			if (key & LEFT) sel = sel >= CHEAT_ROWS ? sel - CHEAT_ROWS : 0;
			if ((key & A_BTN) && !(key & (UP + DOWN + LEFT + RIGHT)))
			{
				if (cheat_is_on(c, &value))
				{
					cheat_set(c, 0, 0);
					changed = 1;
				}
				else if (cheat_asks(c))
				{
					edit = value;
					msg = 4;
				}
				else
				{
					msg = cheat_msg(cheat_set(c, 1, 0));
					changed = 1;
				}
			}
		}
		draw_cheats_menu(&l, n, sel, msg, edit);
	}
	while (~REG_P1 & (B_BTN + L_BTN + R_BTN))
	{
		waitframe();
	}
	drawui1();
	scrollr(0);
#if CARTSRAM
	if (changed && !cheat_remember())
	{
		writeerror();
	}
#endif
	return 0;
}

static void cheats_menu(void)
{
	menu_stack(cheats_menu_run, 0);
}

//Credits (main menu): the people and projects Satoru builds on, as in the README's list
//(Satoru's own author is in the menu header), then the special thanks and who gave test carts.
//Pages of up to 16 lines, separated by 0; names and project names are not translated. No #, $, %,
//[, ], _ or &: menu tiles in this font (pocketnes_text.c)
static const char *const credits_text[] = {
	"FluBBa - Goomba",
	"Dwedit - Goomba Color",
	"EvilJagaGenius (Jaga) -",
	"   Jagoomba Color",
	"Minucce, Sterophonick,",
	"EZ-Flash, Nuvie, Radimerry,",
	"Therealteamplayer -",
	"   Jagoomba Color",
	"Michele Primavera",
	"   (michyprima) - MiGoomba,",
	"   Maelle",
	"Endrift - mGBA",
	"Lior Halphon (LIJI32) -",
	"   SameBoy",
	0,
	"Lesserkuma - batteryless",
	"   saving",
	"Sindre Aamas, libretro -",
	"   Gambatte",
	"libretro-database - cheats",
	"   (CC BY-SA 4.0)",
	"Nintendo Power 62-83 -",
	"   Super Game Boy palettes",
	"gbdev - Pan Docs",
	"Markus F.X.J. Oberhumer -",
	"   miniLZO",
	"c-sp - game-boy-test-roms",
	"aaaaaa123456789 - rtc3test",
	"pret - pokecrystal",
	0,
	"Special thanks:",
	"Eric, Xaver, Cori, Angos,",
	"Leon, Isabella, Chantal",
	"",
	"chiscart - test carts:",
	"   Chisflash 1.0G, 1.0V, 1.1,",
	"   Super Chis",
	0,
};

void credits()
{
	const char *const *line = credits_text;
	const char *const *end = credits_text + ARRSIZE(credits_text);
	int page = 1, pages = 0, key, row;
	for (line = credits_text; line < end; line++)
	{
		pages += !*line;
	}
	line = credits_text;
	while (line < end)
	{
		cls(2);
		strcpy(str, " # ");
		strcat(str, L->credits);
		row = strlen(str);			//" 1/2"
		str[row] = ' ';
		str[row + 1] = '0' + page++;
		str[row + 2] = '/';
		str[row + 3] = '0' + pages;
		str[row + 4] = 0;
		drawtext(33, str, -2);
		for (row = 35; *line; line++, row++)
		{
			drawtext(row, (char *)*line, 0);
		}
		line++;
		if (page == 2)
		{
			scrolll(0);
		}
		waitkey();
	}
	drawui1();
	scrollr(0);
	do {				//until the key is let go (as subui)
		waitframe();
		key = ~REG_P1;
	} while (key & (A_BTN + B_BTN + START));
}

void restart()
{
#if MOVIEPLAYER
	restart_rommenu();
	return;
#endif

#if CARTSRAM
	writeconfig();					//save any changes
#endif
#if FLASHCART
	batteryless_save(0, 9);
#endif
#if SLOW_ROM_CART
	ds_all(DS_MENU);
#endif
	scrolll(1);
	jump_to_rommenu();
}

void exit_()
{
#if CARTSRAM
#if !defined(EZFLASH_OMEGA_BUILD) || EZFLASH_DE_BUILD
	writeconfig();					//save any changes
#endif
#endif
#if FLASHCART
	batteryless_save(0, 9);
#endif
#if SLOW_ROM_CART
	if (!ds_leave())
	{
		drawui1();
		return;
	}
#endif
	fadetowhite();
	REG_DISPCNT=FORCE_BLANK;		//screen OFF
	REG_BG0HOFS=0;
	REG_BG0VOFS=0;
	REG_BLDMOD=0;					//no blending
#if POGOSHELL
	*(vu32*)0x0203FBFC = 0;			//Satoru looks here at its start whether Pogoshell has started it (main.c), and the game's
#endif								//cart RAM was here: with a word like $08080404 in it there was no list, only an empty screen
	doReset();
}

void sleep_()
{
#if FLASHCART
	if (batteryless_save(0, 9))
		drawui1();
#endif
	fadetowhite();
	suspend();
	setdarkness(16);			//restore screen (black behind the menu)
	while((~REG_P1)&0x3ff) {
		waitframe();				//(polling REG_P1 too fast seems to cause problems)
	}
}
void fadetowhite()
{
	int i;
	for(i=16;i>=0;i-=2) {
		setdarkness(i);			//go from dark to normal
		waitframe();
	}
	for(i=0;i<17;i++) {				//fade to white
		setbrightnessall(i);		//go from normal to white
		waitframe();
	}
}

/*
void scrolll(int f)
{
	int i;
	for(i=0;i<9;i++)
	{
		if(f) setdarkness(8+i);	//Darken screen
		ui_x=i*32;
		move_ui_wait();
	}
}
void scrollr()
{
	int i;
	for(i=8;i>=0;i--)
	{
		ui_x=i*32;
		move_ui_wait();
	}
	cls(2);							//Clear BG2
}
*/

void swapAB()
{
	joycfg^=0x400;
}

void menukeyset()	//the keys that open the menu in a game: L+R or L+Select (timeout.s line0; kept in the config)
{
	joycfg^=0x800;
}

void autostateset()
{
	autostate ^= 1;
}

void loadaskset()	//sram.c quickload_run, loadstatemenu
{
	autostate ^= LOAD_UNASKED;
}

void autosaveset()	//sram.c auto_save_sram_hook, auto_save_check
{
	autostate ^= AUTOSAVE_OFF;
}

int palette_builtin_count(void)	//the palettes in GBPalettes (gbpalettes.s); own ones follow
{
	return ARRSIZE(paltxt);
}
int palette_count(void)	//sram.c: palettes kept per game must be one of these
{
	return ARRSIZE(paltxt) + CUSTOM_PALS;
}
const char *palette_name(int index, char *buf)	//buf: at least 24 bytes, for an own palette's name
{
	if (index < ARRSIZE(paltxt))
	{
		return paltxt[index];
	}
	strcpy(buf, L->custompal);
	strcat(buf, " ");
	buf[strlen(buf) + 1] = 0;
	buf[strlen(buf)] = '1' + index - ARRSIZE(paltxt);
	return buf;
}
#define PALS_PER_PAGE 15
void draw_palette_list()
{
	//pages of PALS_PER_PAGE palettes: Up/Down select (into the next page at the ends),
	//Left/Right turn the page; the header shows "Palette: < page/pages >"
	int row,item,num_pals,page,pages,first;
	char head[40];
	char *d;
	
	palettebank=selected;
	paletteinit();
	PaletteTxAll();
	transfer_palette();
	
	cls(2);
	
	num_pals=palette_count();
	pages=(num_pals+PALS_PER_PAGE-1)/PALS_PER_PAGE;
	page=selected/PALS_PER_PAGE;
	first=page*PALS_PER_PAGE;
	
	strcpy(head,L->palette);
	d=head+strlen(head);
	*d++='<'; *d++=' ';
	if (page+1>=10) *d++='0'+(page+1)/10;
	*d++='0'+(page+1)%10;
	*d++='/';
	if (pages>=10) *d++='0'+pages/10;
	*d++='0'+pages%10;
	*d++=' '; *d++='>'; *d=0;
	drawtext(32,head,-1);
	
	for (row=0; row<PALS_PER_PAGE; row++)
	{
		item=first+row;
		if (item>=num_pals) break;
		chipline(34+row,palette_name(item,head),selected==item);
	}
}


//Palette editor for the own palettes (sram.c custom_pal): three groups (background, sprites 1,
//sprites 2) of four colours, drawn as swatches in the menu tile colours (pocketnes_text.c
//drawswatch) beside the game's picture, which stays on screen and shows each change at once;
//every change is saved.
//The pad picks a colour; A edits it: Left/Right pick R, G or B, Up/Down change it (0-31, repeats
//when held), A or B end editing. B (or L+R) goes back.
extern const u8 GBPalettes[];
static void palette_colours(int index, u16 *cols)	//a palette's 12 colours: background, sprites 1, 2
{
	static const u8 groups[3] = { 0, 2, 3 };	//GBPalettes' groups the DMG display uses for them
	int g, i;
	if (index >= palette_builtin_count())
	{
		if (!get_custom_palette(index - palette_builtin_count(), cols))
		{
			index = 1;	//never saved: greyscale
		}
		else
		{
			return;
		}
	}
	for (g = 0; g < 3; g++)
	{
		for (i = 0; i < 4; i++)
		{
			const u8 *q = GBPalettes + index * 48 + groups[g] * 12 + i * 3;
			cols[g * 4 + i] = (q[0] >> 3) | (q[1] >> 3) << 5 | (q[2] >> 3) << 10;
		}
	}
}
static void draw_palette_editor(int n, const u16 *cols, int cur, int ch)
{
	//Laid out around the game's picture (160x144 in the middle of the screen), which stays on
	//screen while a palette is edited: the name above it, the 12 swatches in the 5 columns left
	//of it, R G B in the 5 columns right of it, one line of help below it.
	static const char chname[3] = { 'R', 'G', 'B' };
	static const char *const group[3] = { "BG", "OBJ0", "OBJ1" };	//(L->palgroup has no room here)
	int g, i;
	char *d;
	cls(2);
	str[0] = ' ';
	strcpy(str + 1, L->custompal);
	d = str + strlen(str);
	*d++ = ' ';
	*d++ = '1' + n;
	*d = 0;
	drawtext(32, str, -2);
	for (g = 0; g < 3; g++)
	{
		int row = 33 + g * 6;
		for (i = 0; group[g][i]; i++)
		{
			drawtile(row, i, group[g][i], cur / 4 == g);
		}
		for (i = 0; i < 4; i++)
		{
			drawtile(row + 1 + i, 0, cur == g * 4 + i ? '>' : ' ', ch >= 0);
			drawswatch(row + 1 + i, 1, g * 4 + i);
		}
	}
	for (i = 0; i < 3; i++)
	{
		int v = (cols[cur] >> (i * 5)) & 31, row = 34 + i * 2, pal = ch >= 0;
		drawtile(row, 25, ch == i ? '>' : ' ', pal);
		drawtile(row, 26, chname[i], pal);
		drawtile(row, 27, '0' + v / 10, pal);
		drawtile(row, 28, '0' + v % 10, pal);
	}
	drawtext(51, L->paledit[ch >= 0 ? 2 : 0], -1);
}
static void edit_custom_palette(int n, int from)
{
	u16 cols[12];
	int key, cur = 0, ch = -1, i, rep = 0, show = 0;
	if (!get_custom_palette(n, cols))
	{
		palette_colours(from, cols);	//a new one starts as a copy of the palette shown before
		save_custom_palette(n, cols);
	}
	palettebank = palette_builtin_count() + n;
	paletteinit();
	PaletteTxAll();
	transfer_palette();
	for (i = 0; i < 12; i++)
	{
		set_swatch(i, cols[i]);
	}
	draw_palette_editor(n, cols, cur, ch);
	oldkey = ~REG_P1;
	for (;;)
	{
		key = getmenuinput(0);
		if (ch >= 0 && (oldkey & (UP + DOWN)))	//held Up/Down repeat after a third of a second
		{
			if (++rep > 20 && (rep & 3) == 0)
			{
				key |= oldkey & (UP + DOWN);
			}
		}
		else
		{
			rep = 0;
		}
		if ((oldkey & (L_BTN + R_BTN)) == L_BTN + R_BTN)
		{
			break;
		}
		if (ch < 0)
		{
			if (key & B_BTN)
			{
				break;
			}
			if (key & A_BTN) ch = 0;
			if (key & UP) cur = (cur + 8) % 12;
			if (key & DOWN) cur = (cur + 4) % 12;
			if (key & LEFT) cur = (cur & ~3) | ((cur + 3) & 3);
			if (key & RIGHT) cur = (cur & ~3) | ((cur + 1) & 3);
		}
		else
		{
			if (key & (A_BTN + B_BTN)) ch = -1;
			if (key & LEFT) ch = (ch + 2) % 3;
			if (key & RIGHT) ch = (ch + 1) % 3;
			if (key & (UP + DOWN))
			{
				int v = ((cols[cur] >> (ch * 5)) & 31) + (key & UP ? 1 : -1);
				if (v >= 0 && v <= 31)
				{
					cols[cur] = (cols[cur] & ~(31 << (ch * 5))) | v << (ch * 5);
					set_swatch(cur, cols[cur]);
					save_custom_palette(n, cols);
					paletteinit();
					PaletteTxAll();
					transfer_palette();
				}
			}
		}
		show = 2;			//the game stays on screen behind the editor
		display_preview(&show);
		if (key & (A_BTN + B_BTN + UP + DOWN + LEFT + RIGHT))
		{
			draw_palette_editor(n, cols, cur, ch);
		}
	}
	while (~REG_P1 & (B_BTN + L_BTN + R_BTN))
	{
		waitframe();
	}
	loadfontpal();		//the menu tile colours back
}

void chpalette()
{
	int key,num_pals=palette_count(),show=0,from=palettebank;
	int pages=(num_pals+PALS_PER_PAGE-1)/PALS_PER_PAGE;

	selected=palettebank;
	draw_palette_list();
	oldkey=~REG_P1;			//reset key input
	do {
		key=getmenuinput(0);
		if(key&(UP+DOWN+LEFT+RIGHT)) {
			int page=selected/PALS_PER_PAGE, row=selected%PALS_PER_PAGE;
			if(key&UP) selected=(selected+num_pals-1)%num_pals;
			if(key&DOWN) selected=(selected+1)%num_pals;
			if(key&(LEFT+RIGHT)) {
				page=(page+(key&RIGHT ? 1 : pages-1))%pages;
				selected=page*PALS_PER_PAGE+row;
				if(selected>=num_pals) selected=num_pals-1;
			}
			draw_palette_list();
			show=PREVIEW_FRAMES;
		}
		display_preview(&show);
	} while(!(key&(A_BTN+B_BTN+R_BTN+L_BTN)));
	if ((key&A_BTN) && selected>=palette_builtin_count()) {
		edit_custom_palette(selected-palette_builtin_count(),from);	//A on an own palette: edit it
		return;
	}
	if (!(key&A_BTN)) {		//B (or L+R): back to the palette from before the list
		palettebank=from;
		paletteinit();
		PaletteTxAll();
		transfer_palette();
	}
	while(key&(B_BTN+L_BTN+R_BTN)) {
		waitframe();		//(polling REG_P1 too fast seems to cause problems)
		key=~REG_P1;
	}
}

/*void border() {
	bcolor++;
	if(bcolor>=4)
		bcolor=0;
	makeborder();
}
*/

//void detect(void) {
//	gbadetect^=1;
//}
void gbtype()
{
	request_gb_type=(request_gb_type+1) % 4;
}
void gbatype()
{
	request_gba_mode=!request_gba_mode;
}
void colorset()
{
	colorcorrect = colorcorrect ? 0 : 1;
	color_correct_refresh();
	transfer_palette();				//make new palette visible
}
void display_hotkey()	//R+Right or R+Left in a game (timeout.s; io.s refreshNESjoypads hides the direction
{				//from the game): the next screen mode or the one before, at once. Between full
				//screen modes only the scaling changes (full_vblank sets it every frame).
	extern u8 g_cartflags;	//Not where R is the game's: a tilt cart (MBC_TIL: R gives the game the D-pad;
	extern u8 mapperstate[];	//not with a real tilt sensor, mbc7.c flags bit 1), autofire with R
	if (((g_cartflags & 0x10) && !(mapperstate[10] & 2)) || (~joycfg & ((A_BTN | B_BTN) << 16)))
		return;
	stretchmode = (stretchmode + ((AGBinput & RIGHT) ? 1 : 3)) % 4;
	if (stretchmode == 0)
		full_leave();		//back to the tile display
}
void screenset()
{
	stretchmode = (stretchmode + 1) % 4;	//normal, full screen, 4:3, 10:9 (fullscreen.s)
}
void fsrateset()
{
	fs_rate = (fs_rate + 1) % 5;
}
void fslinepalset()
{
	fs_linepal_off ^= 1;
}
void sgbpalnum()
{
	sgb_palette_number=(sgb_palette_number+1)&3;
}
void timermode()
{
	doubletimer=(doubletimer+1) % 3;
	if (doubletimer==0) doubletimer=1;
	update_doublespeed_ui();
}
void changeautoborder()
{
	auto_border=!auto_border;
}
//Satoru border (satoruborder.c) around the picture of games without an SGB border of their own: off or
//one of the design's three. On shows it at once (the menu's way out moves it in), off empties it if it is the one shown
void satoruborderset()
{
	int n = ((g_satoru_border & 1 ? BORDER_NOW + 1 : 0) + 1) & 3;	//(0 off, 1-3)
	g_satoru_border = (g_satoru_border & ~1) | (n != 0);
	if (n)
	{
		BORDER_SET(n - 1);
		if (!(ui_border_visible & 2) || (g_satoru_border & 2))	//no border, or ours (emptied)
			satoru_border_load();
	}
	else if (g_satoru_border & 2)
		satoru_border_clear();	//(still "shown": ours, emptied)
}
//EWRAM with 1 wait state instead of 2: a few % faster (Satoru keeps its per-line buffers there),
//but the GBA Micro and the DS crash with it. Not saved, so a power cycle always undoes it.
u8 fast_ewram=0;
void ewramset()
{
	if(gbaversion==4)		//a DS (the BIOS says so; a Micro has the GBA's and cannot be told): Normal stays
		return;
	fast_ewram=!fast_ewram;
	REG_WRWAITCTL=fast_ewram?0x0E000020:0x0D000020;
}
//ROM wait states (rom_speed, main.c): fast from the start where the cart can do it, and only there
void romspeedset()
{
	rom_speed(!rom_fast());
}
void changelcdhack()
{
	g_lcdhack++;
	if (g_lcdhack>=4) g_lcdhack=0;
	update_lcdhack();
}
#if 0
void changedmamode()
{
	if (_dmamode < 2)
	{
		_dmamode ^= 1;
	}
}
#endif

#if SPEEDHACKS_OLD
u32*const speedhack_buffers[]=
{
	SPEEDHACK_FIND_JR_NZ_BUF,
	SPEEDHACK_FIND_JR_Z_BUF,
	SPEEDHACK_FIND_JR_NC_BUF,
	SPEEDHACK_FIND_JR_C_BUF
};
const int num_speedhack_buffers=4;
const int MAX_SPEEDHACK_LENGTH=16;

__inline void clear_speedhack_find_buffers(void)
{
	int i;
	for (i=0;i<num_speedhack_buffers;i++)
	{
		memset (speedhack_buffers[i],0,64);
	}
}
void autodetect_speedhack(void)
{
	int oldvblank;
	if (g_hackflags==0)
	{
		clear_speedhack_find_buffers();
		g_hackflags=1;
		cpuhack_reset();
		oldvblank=novblankwait;  //preserve vblank
		
#if CARTSRAM
		//Ensure that game has SRAM before running
		if (get_sram_owner()==0)
		{
			get_saved_sram();
		}
		writeconfig();			//save any changes
#endif
		
		run(0);
		
#if CARTSRAM
		{
			//If game changed sram, save it now.
			int savesuccess=backup_gb_sram(1);
			if (!savesuccess)
			{
				drawui1();
				REG_BG2HOFS=0;
			}
		}
#endif		
		
		
		
		novblankwait=oldvblank;
		dontstop=1;
		find_best_speedhack();
	}
	else // if (g_hackflags!=1)  //no more deleayed searches
	{
		g_hackflags=0;
		cpuhack_reset();
	}
}


void find_best_speedhack(void)
{
	unsigned int max=0,val,branchlength;
	int hacktype=-1;
	int h;
	u32 *arr;
	int i,maxindex=-1;
	for (h=0;h<num_speedhack_buffers;h++)
	{
		arr=speedhack_buffers[h];
		for (i=0;i<MAX_SPEEDHACK_LENGTH;i++)
		{
			val=arr[i];
			if (val>max)
			{
				maxindex=i;
					hacktype=h;
				max=val;
			}
		}
	}
	
	if (hacktype>=0)
	{
		branchlength=maxindex+2;
//		hacktype=hacktypes[hacktype];
//		if (hacktype==0x4C)
//		{
//			branchlength-=2;
//		}
		g_hackflags=hacktype+2;
		g_hackflags2=branchlength;
		cpuhack_reset();
	}
	else
	{
		g_hackflags=0;
		cpuhack_reset();
	}
}
#endif

//Clock menu (the clock tile, for a game with a clock: MBC3, HuC-3 or TAMA5; rtc.c clock_get).
//Main page: a card with the clock as of now in large digits (GBA sprites, drawn here), and a list
//with a coloured chip per line: date and time (opens the field page), -/+ 1 hour, 1 day, 7 days
//(Left back, Right or A on), take the GBA clock, use the GBA clock (on/off), Save. The field page
//sets the clock field by field (Left/Right, held: repeats, faster after a while) and resets it.
//Nothing reaches the game before Save, which sets the clock and keeps it in the save; B with
//changes not saved asks once more.
//The sprites take the icon tiles' place (icons_take, icons_hide give the game's back); OBJ palette
//13 and colour 1 of the highlighted font palette (the selected line's background) are put back.
enum { CF_DAYS, CF_HOUR, CF_MIN, CF_SEC, CF_HALT, CF_CARRY, CF_YEAR, CF_MONTH, CF_DAY, CF_WDAY,
	CA_RESET, CM_EDIT, CM_HOUR, CM_DAY, CM_WEEK, CM_GBA, CM_USEGBA, CM_SAVE };
static int clock_items(const gclock_t *c, u8 *it)	//the main page's lines
{
	int n = 0;
	it[n++] = CM_EDIT;
	it[n++] = CM_HOUR;
	it[n++] = CM_DAY;
	it[n++] = CM_WEEK;
	if (rtc_present())
	{
		it[n++] = CM_GBA;
	}
#if RTCSUPPORT
	if (rtc & 1)		//a cart with a clock: whether the games' clocks follow it (a wrong one can be switched off)
	{
		it[n++] = CM_USEGBA;
	}
#endif
	it[n++] = CM_SAVE;
	return n;
}
static int clock_fields(const gclock_t *c, u8 *it)	//the field page's lines
{
	static const u8 mbc3[] = { CF_DAYS, CF_HOUR, CF_MIN, CF_SEC, CF_HALT, CF_CARRY };
	static const u8 huc3[] = { CF_DAYS, CF_HOUR, CF_MIN };
	static const u8 tama5[] = { CF_YEAR, CF_MONTH, CF_DAY, CF_WDAY, CF_HOUR, CF_MIN, CF_SEC, CF_HALT };
	const u8 *f = c->kind == CLK_MBC3 ? mbc3 : c->kind == CLK_HUC3 ? huc3 : tama5;
	int n = c->kind == CLK_MBC3 ? sizeof(mbc3) : c->kind == CLK_HUC3 ? sizeof(huc3) : sizeof(tama5), k;
	for (k = 0; k < n; k++)
	{
		it[k] = f[k];
	}
	it[n++] = CA_RESET;
	return n;
}
static int clock_month_len(const gclock_t *c)
{
	static const u8 len[12] = { 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 };
	return len[(c->month + 11) % 12] + (c->month == 2 && (c->year & 3) == 0);
}

//---- the clock menu's sprites (OAM 96-123, cells from ICON_CELL)
#define CK_PAL 13
#define CK_FONTPAL ((u16*)FONT_PAL)
enum { CK_FILL = 1, CK_LINE = 10, CK_BAR = 11, CK_GREEN = 12, CK_RED = 13, CK_BLUE = 14 };	//palette 13; 2-9: the font's
#define CK_W 232		//the card: 232x28 at (4,8), as 64x32, 64x32, 64x32, 32x32, 8x32
#define CK_H 28
#define CK_X 4
#define CK_Y 8
#define CK_ICONS 116		//cells: the line chips (16x16, 4 cells each, 7), then the bar's 32x8 strip
#define CK_STRIP (CK_ICONS + 28)
#define CK_OAM 96
#define CK_ROW0 (n < 7 ? 6 : 5)	//the main page's first line (screen row), one every 2 rows (7 lines: up
				//to the card, so the bar stays off the help line)
static const u8 ck_hue[] = { 5, 0, 4, 2, 3, 3, 1 };	//CM_EDIT.. CM_SAVE: colours of the icon tiles
extern int lookup_character(int character);
static void ck_px(int x, int y, int c)		//a pixel of the card
{
	static const u8 sx[5] = { 0, 64, 128, 192, 224 }, sw[5] = { 8, 8, 8, 4, 1 }, sc[5] = { 0, 32, 64, 96, 112 };
	int sp = x < 192 ? x >> 6 : x < 224 ? 3 : 4, lx = x - sx[sp], sh = (lx & 3) * 4;
	u16 *p = (u16*)ICON_VRAM + (sc[sp] + (y >> 3) * sw[sp] + (lx >> 3)) * 16 + (y & 7) * 2 + ((lx & 7) >> 2);
	*p = (*p & ~(15 << sh)) | c << sh;
}
static void ck_text(int x, int y, const char *s, int col, int big)	//font glyphs on the card: in
{									//their own colours (col 0) or one, 1x or 2x
	for (; *s; s++, x += 8 << big)
	{
		const u32 *g = (const u32*)((u8*)MEM_VRAM + FONT_CHAR_PAGE * 16384) + lookup_character(*s) * 8;
		int gx, gy;
		for (gy = 0; gy < 8; gy++)
		{
			for (gx = 0; gx < 8; gx++)
			{
				int v = g[gy] >> (gx * 4) & 15;
				if (v < 2)
				{
					continue;
				}
				v = col ? col : v;
				if (big)
				{
					ck_px(x + 2 * gx, y + 2 * gy, v); ck_px(x + 2 * gx + 1, y + 2 * gy, v);
					ck_px(x + 2 * gx, y + 2 * gy + 1, v); ck_px(x + 2 * gx + 1, y + 2 * gy + 1, v);
				}
				else
				{
					ck_px(x + gx, y + gy, v);
				}
			}
		}
	}
}
static char *ck_num(char *d, int v, int w)	//v in w digits, then a 0
{
	int i;
	for (i = w - 1; i >= 0; i--, v /= 10)
	{
		d[i] = '0' + v % 10;
	}
	d[w] = 0;
	return d + w;
}
static void ck_card(const gclock_t *c)		//the card: the clock in large digits
{
	char t[12], *d;
	int x, y;
	memset32(ICON_VRAM, 0x11111111u * CK_FILL, 116 * 32);
	for (y = CK_H; y < 32; y++)		//(below the card: nothing)
	{
		for (x = 0; x < CK_W; x++)
		{
			ck_px(x, y, 0);
		}
	}
	for (y = 0; y < CK_H; y++)		//rounded corners and the edge
	{
		int dy = y < 3 ? y : y > CK_H - 4 ? CK_H - 1 - y : 3;
		for (x = 0; x < CK_W; x++)
		{
			int dx = x < 3 ? x : x > CK_W - 4 ? CK_W - 1 - x : 3;
			if (dx + dy < 3)
			{
				ck_px(x, y, 0);
			}
			else if (dx + dy == 3 || y == 0 || y == CK_H - 1 || x == 0 || x == CK_W - 1)
			{
				ck_px(x, y, CK_LINE);
			}
			if (dy == 3 && x == 3)
			{
				x = CK_W - 5;		//(the middle: only its two edge pixels)
			}
		}
	}
	if (c->kind == CLK_TAMA5)		//the date at the left: 20yy, mm-dd
	{
		d = ck_num(t, 2000 + c->year, 4);
		ck_text(10, 4, t, 0, 0);
		d = ck_num(t, c->month, 2);
		*d++ = '-';
		ck_num(d, c->day, 2);
		ck_text(10, 16, t, CK_BLUE, 0);
	}
	else				//the day counter
	{
		ck_text(10, 4, L->clock[CT_CARDDAY], 0, 0);
		ck_num(t, c->days, c->kind == CLK_MBC3 ? 3 : 4);
		ck_text(10, 16, t, CK_BLUE, 0);
	}
	d = ck_num(t, c->h, 2);
	*d++ = ':';
	d = ck_num(d, c->m, 2);
	if (c->kind != CLK_HUC3)
	{
		*d++ = ':';
		ck_num(d, c->s, 2);
	}
	ck_text(c->kind == CLK_HUC3 ? 108 : 88, 6, t, 0, 1);
	for (y = 0; y < 5; y++)			//running (green) or stopped (red)
	{
		for (x = 0; x < 5; x++)
		{
			if ((x == 0 || x == 4) && (y == 0 || y == 4))
			{
				continue;
			}
			ck_px(CK_W - 12 + x, 5 + y, c->stopped ? CK_RED : CK_GREEN);
		}
	}
}
static void ck_load(void)		//the chips, the bar's strip, the palette
{
	u16 *v = (u16*)ICON_VRAM + CK_ICONS * 16;
	int k, x, y, white = DESIGN_NOW == DESIGN_WHITE;	//the white design: its font runs from white to dark
	for (k = 0; k < 7; k++, v += 64)	//16x16: cells (0,0) (1,0) (0,1) (1,1)
	{
		int b = 3 + 2 * ck_hue[k];
		memset32(v, 0, 128);
		for (y = 1; y < 15; y++)
		{
			for (x = 1; x < 15; x++)
			{
				int dx = x < 3 ? x - 1 : x > 12 ? 14 - x : 2, dy = y < 3 ? y - 1 : y > 12 ? 14 - y : 2;
				u16 *p = v + ((y >> 3) * 2 + (x >> 3)) * 16 + (y & 7) * 2 + ((x & 7) >> 2);
				if (dx + dy >= 2)
				{
					*p |= (y > 11 ? b + 1 : b) << ((x & 3) * 4);
				}
			}
		}
	}
	memset32(v, 0, 128);			//the strip: its lowest 3 rows (flipped: the highest)
	memset32(v + 10, 0x11111111u * CK_BAR, 12);
	memset32(v + 26, 0x11111111u * CK_BAR, 12);
	memset32(v + 42, 0x11111111u * CK_BAR, 12);
	memset32(v + 58, 0x11111111u * CK_BAR, 12);
	v = (u16*)0x05000200 + CK_PAL * 16;	//palette 13: the card, the bar, the font's colours
	for (k = 2; k < 10; k++)
	{
		v[k] = white ? (6 + (k - 2) * 25 / 7) * 0x0421 : CK_FONTPAL[k];	//(the white design: greys up to white, for the dark card)
	}
	v[CK_FILL] = 0x1462;			//(22,26,40)
	v[CK_LINE] = 0x2D07;			//(60,68,92)
	v[CK_BAR] = white ? 0x5B9E : 0x20A3;	//(28,44,70); the white design: pale gold (240,224,176)
	v[CK_GREEN] = 0x3324;			//(34,200,100)
	v[CK_RED] = 0x2D3C;			//(225,75,95)
	v[CK_BLUE] = white ? ((const u16*)design_colours())[16 + 3] : CK_FONTPAL[16 + 8];	//the highlighted font's colour (white design: the chosen tile's)
	memcpy32((u16*)0x05000200 + 14 * 16, design_colours(), 64);	//the chips: as the icon tiles
	CK_FONTPAL[16 + 1] = v[CK_BAR];		//the selected line's background
}
static void ck_sprites(int n, int sel, int page)	//card, chips, bar
{
	u16 *o = AGB_OAM16 + CK_OAM * 4;
	static const u8 sx[5] = { 0, 64, 128, 192, 224 };
	static const u16 a0[5] = { 0x4000, 0x4000, 0x4000, 0x0000, 0x8000 }, a1[5] = { 0xC000, 0xC000, 0xC000, 0x8000, 0x4000 };
	static const u8 sc[5] = { 0, 32, 64, 96, 112 };
	int k, y = 8 * (CK_ROW0 + 2 * sel);
	icons_blank();
	for (k = 0; k < 5; k++, o += 4)
	{
		o[0] = CK_Y | a0[k] | 0x0400;		//(semi-transparent, as the icon tiles: the menu darkens the rest)
		o[1] = (CK_X + sx[k]) | a1[k];
		o[2] = (ICON_CELL + sc[k]) | CK_PAL << 12;
	}
	for (k = 0; page == 0 && k < n; k++, o += 4)
	{
		o[0] = ((8 * (CK_ROW0 + 2 * k) - 4) & 0xFF) | 0x0400;
		o[1] = 8 | 0x4000;
		o[2] = (ICON_CELL + CK_ICONS + 4 * k) | (k == sel ? 15 : 14) << 12;
	}
	for (k = 0; page == 0 && k < 16; k++, o += 4)	//above and below the selected line
	{
		o[0] = (k < 8 ? y - 8 : y + 8) | 0x4400;
		o[1] = (32 * (k & 7)) | ((k & 7) == 7 ? 0 : 0x4000) | (k < 8 ? 0 : 0x2000);
		o[2] = (ICON_CELL + CK_STRIP) | CK_PAL << 12;
	}
}
static void draw_clock_menu(const gclock_t *c, const u8 *it, int n, int sel, int dirty, int msg, int page)
{
	static const char *const kind[4] = { "", " (MBC3)", " (HuC-3)", " (TAMA5)" };
	static const u8 text[] = { CT_DAYS, CT_HOUR, CT_MIN, CT_SEC, CT_HALT, CT_CARRY, CT_YEAR, CT_MONTH,
		CT_DAY, CT_WDAY, CT_RESET, CT_EDIT, CT_ADD_H, CT_ADD_D, CT_ADD_W, CT_GBA, CT_USEGBA, CT_SAVE };
	int k;
	cls(2);
	strcpy(str, " ");
	strcat(str, L->clock[CT_TITLE]);
	strcat(str, kind[c->kind]);
	if (dirty)
	{
		strcat(str, " *");
	}
	drawtext(32, str, -1);
	for (k = 0; k < n; k++)
	{
		int v = -1, w = 2;
		strcpy(str, L->clock[text[it[k]]]);
		if (page)		//the field page: a line each, "name: value"
		{
			switch (it[k])
			{
			case CF_DAYS: v = c->days; w = c->kind == CLK_MBC3 ? 3 : 4; break;
			case CF_HOUR: v = c->h; break;
			case CF_MIN: v = c->m; break;
			case CF_SEC: v = c->s; break;
			case CF_YEAR: v = c->year; break;
			case CF_MONTH: v = c->month; break;
			case CF_DAY: v = c->day; break;
			case CF_WDAY: v = c->wday; w = 1; break;
			case CF_HALT: strcat(str, L->onoff[c->stopped != 0]); break;
			case CF_CARRY: strcat(str, L->onoff[c->carry != 0]); break;
			}
			if (v >= 0)
			{
				ck_num(str + strlen(str), v, w);
			}
			drawtext(32 + 6 + k, str, k == sel);
		}
		else			//the main page: the name from column 4 (after the chip), a value at the right
		{
			const char *val = it[k] == CM_HOUR ? "-  1  +" : it[k] == CM_DAY ? "-  1  +" : it[k] == CM_WEEK ? "-  7  +" :
				it[k] == CM_EDIT ? ">" : it[k] == CM_USEGBA ? L->onoff[rtc_present()] : "";
			int row = 32 + CK_ROW0 + 2 * k, i, len = strlen(str);
			while (len && (str[len - 1] == ' ' || str[len - 1] == ':'))
			{
				str[--len] = 0;
			}
			for (i = 0; i < 30; i++)	//the selected line on the bar's colour (colour 1 of the
			{				//highlighted font: & is a tile of it)
				int ch = i >= 4 && i - 4 < len ? str[i - 4] : ' ';
				int vi = i - (29 - (int)strlen(val));
				if (vi >= 0 && val[vi])
				{
					ch = val[vi];
				}
				if (k == sel)
				{
					drawtile(row, i, ch == ' ' ? '&' : ch, 1);
				}
				else if (i < 29)
				{
					drawtile(row, i, ch, 0);
				}
			}
		}
	}
	strcpy(str, L->clock[msg & 0xFF]);
	if ((msg & 0xFF) == CT_GAMETIME)	//the time the game shows once the clock is saved (hours << 8, minutes << 16)
	{
		char *e = ck_num(str + strlen(str), msg >> 8 & 0xFF, 2);
		*e++ = ':';
		ck_num(e, msg >> 16 & 0xFF, 2);
	}
	drawtext(51, str, -1);
}
//Left/Right on a field: d = -1 or +1, step: 1, or 10 (held for a while) for the long ranges
static void clock_step(gclock_t *c, int f, int d, int step)
{
	int v, lo = 0, hi;
	switch (f)
	{
	case CF_DAYS: v = c->days; hi = c->kind == CLK_MBC3 ? 511 : 4095; break;
	case CF_HOUR: v = c->h; hi = 23; step = 1; break;
	case CF_MIN: v = c->m; hi = 59; step = 1; break;
	case CF_SEC: v = c->s; hi = 59; step = 1; break;
	case CF_HALT: c->stopped = !c->stopped; return;
	case CF_CARRY: c->carry = !c->carry; return;
	case CF_YEAR: v = c->year; hi = 99; break;
	case CF_MONTH: v = c->month; lo = 1; hi = 12; step = 1; break;
	case CF_DAY: v = c->day; lo = 1; hi = clock_month_len(c); step = 1; break;
	case CF_WDAY: v = c->wday; hi = 6; step = 1; break;
	default: return;
	}
	v += d * step;
	if (v > hi) v = lo + (v - hi - 1) % (hi - lo + 1);	//round
	if (v < lo) v = hi - (lo - v - 1) % (hi - lo + 1);
	switch (f)
	{
	case CF_DAYS: c->days = v; break;
	case CF_HOUR: c->h = v; break;
	case CF_MIN: c->m = v; break;
	case CF_SEC: c->s = v; break;
	case CF_YEAR: c->year = v; break;
	case CF_MONTH: c->month = v; break;
	case CF_DAY: c->day = v; break;
	case CF_WDAY: c->wday = v; break;
	}
	if (c->kind == CLK_TAMA5 && c->day > clock_month_len(c))
	{
		c->day = clock_month_len(c);
	}
}
static void rtc_menu(void)
{
	gclock_t c;
	u8 it[12];
	u16 keep[17];			//OBJ palette 13, colour 1 of the highlighted font palette
	int n, sel = 0, key, rep = 0, dirty = 0, msg = CT_HELP, leave = 0, page = 0, back = 0;
	clock_get(&c);
	if (c.kind == CLK_NONE)
	{
		return;
	}
	n = clock_items(&c, it);
	draw_clock_menu(&c, it, n, sel, dirty, msg, page);
	scrolll(0);
	memcpy(keep, (u16*)0x05000200 + CK_PAL * 16, 32);
	keep[16] = CK_FONTPAL[16 + 1];
	icons_take();
	ck_load();
	ck_card(&c);
	draw_clock_menu(&c, it, n, sel, dirty, msg, page);	//(drawtile: only on the page on screen)
	ck_sprites(n, sel, page);
	oldkey = ~REG_P1;
	for (;;)
	{
		int d = 0, redo = 0;
		key = getmenuinput(0);
		if (oldkey & (LEFT + RIGHT))		//held Left/Right repeat after a third of a second
		{
			if (++rep > 20 && (rep & 3) == 0)
			{
				key |= oldkey & (LEFT + RIGHT);
			}
		}
		else
		{
			rep = 0;
		}
		if ((oldkey & (L_BTN + R_BTN)) == L_BTN + R_BTN)
		{
			break;
		}
		if (key & B_BTN)
		{
			if (page)			//the field page: back to the main page
			{
				page = 0;
				n = clock_items(&c, it);
				sel = back;
				msg = CT_HELP;
				key &= ~B_BTN;
				redo = 1;
			}
			else if (!dirty || leave)
			{
				break;
			}
			else
			{
				leave = 1;		//changes not saved: B once more leaves without them
				msg = CT_DISCARD;
			}
		}
		else if (key)
		{
			leave = 0;
			msg = page ? CT_HELP2 : CT_HELP;
		}
		if (key & UP) sel = (sel + n - 1) % n;
		if (key & DOWN) sel = (sel + 1) % n;
		if (key & LEFT) d = -1;
		if (key & RIGHT) d = 1;
		if (page)
		{
			if (d && it[sel] < CA_RESET)
			{
				clock_step(&c, it[sel], d, rep > 80 ? 10 : 1);
				dirty = redo = 1;
			}
			if ((key & A_BTN) && it[sel] == CA_RESET)
			{
				c.h = c.m = c.s = 0;
				c.days = 0;
				c.stopped = c.carry = 0;
				c.year = 0;		//TAMA5: (20)00-01-01, a Saturday
				c.month = c.day = 1;
				c.wday = 6;
				dirty = redo = 1;
			}
		}
		else if ((d || (key & A_BTN)) && it[sel] == CM_USEGBA)
		{
			rtc ^= 2;		//kept in the config (sram.c writeconfig); rtc_present() follows it
			n = clock_items(&c, it);
			sel = n - 2;
			redo = 1;
		}
		else if ((d || (key & A_BTN)) && it[sel] >= CM_HOUR && it[sel] <= CM_WEEK)
		{
			static const s32 secs[3] = { 3600, 86400, 7 * 86400 };	//Left: back, Right or A: on
			clock_add(&c, (d < 0 ? -1 : 1) * secs[it[sel] - CM_HOUR]);
			dirty = redo = 1;
		}
		else if (key & A_BTN)
		{
			switch (it[sel])
			{
			case CM_EDIT:
				page = 1;
				back = sel;
				sel = 0;
				n = clock_fields(&c, it);
				msg = CT_HELP2;
				redo = 1;
				break;
			case CM_GBA:
				{
					int r = clock_from_gba(&c);
					if (r == 0) msg = CT_NOGBA;
					else if (r == -2) msg = CT_NOTIME;	//a game whose clock only counts the time gone by (rtc.c)
					else if (r == -3) msg = CT_NOTFOR;	//a game a jump in time harms (Tamagotchi 3)
					else if (r < 0) msg = CT_LOADSAVE;	//Pokemon Gold/Silver/Crystal and hacks (rtc.c)
					else
					{
						if (r > 1) msg = CT_GAMETIME | (r & ~0xFF);	//with the time the game then shows
						dirty = redo = 1;
					}
				}
				break;
			case CM_SAVE:
				clock_set(&c);
				clock_get(&c);		//as the game will read it
				dirty = 0;
				msg = CT_SAVED;
				redo = 1;
				break;
			}
		}
		if (redo)
		{
			ck_card(&c);
		}
		if (key || redo)
		{
			draw_clock_menu(&c, it, n, sel, dirty, msg, page);
			ck_sprites(n, sel, page);
		}
	}
	icons_hide();
	memcpy((u16*)0x05000200 + CK_PAL * 16, keep, 32);
	CK_FONTPAL[16 + 1] = keep[16];
	while (~REG_P1 & (B_BTN + L_BTN + R_BTN))
	{
		waitframe();
	}
	drawui1();
	scrollr(0);
}
