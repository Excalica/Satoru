#include "includes.h"

//Direct-Save of SuperFW (SuperChis and SuperCard, make VARIANT=superchis only). SuperFW starts a game with it if the game
//saves to flash or an EEPROM, and it knows the functions for that: directsave.s has a place for them. Then the save is a file on
//the SD card from the start on, and the battery of the cart is not needed. GBA SRAM is empty at the start, but for the last
//24 bytes, which say where the file is. So:
//ds_init, before anything reads GBA SRAM: the 64 KB of it come from the file (its first half, as SuperFW has GBA SRAM in it without
//Direct-Save).
//ds_frame, once a frame: what has changed goes into the file, in sectors of 4 KB, from a third of a second after the game has
//saved on. The game goes on meanwhile (DS_BACKGROUND, below). In Satoru's menu ds_all, which waits for it: 6 or 7 frames for
//each write. So do Pokemon, whose save has to be there when it says so, and games with 64 KB of cart RAM.
//The file's second half is for ds_save: if the GBA is switched off in the middle of it, the old save is there or the new one.
//Without Direct-Save (SuperFW was told so, or not to patch anything) ds_state.on is 0, and SuperFW writes GBA SRAM into the
//file at its next start, as long as the battery holds.

#if SLOW_ROM_CART

#define SRAM ((u8*)0x0E000000)
#define SECTOR 0x1000
#define CONFIG 0xFFE8			//SuperFW's 24 bytes. Between the writes the game's own are there
#define CONFIG_WORDS 6
#define CONFIG_MAGIC 0xDBDD5CF6
#define WORK (ewram_start + 0xE000)	//behind the list in sram_copy (sram.c): a sector, and the stack for SuperFW's functions.
#define STACK (ewram_start + 0x10000)	//Save code has it only while it runs, as this one:
#define STASH STACK			//4 KB (up to GG_BANK, equates.h)
#define QUIET 20			//frames
#define MINUTE 225			//x 16 frames, as SECONDS(n)
#define SECONDS(n) ((n) * 15 / 4)
#define JOURNAL 16			//the file's sectors for that: 15 with new data
#define ROOM 15
#define HEAD 31				//and this one, which says where they belong, as long as they are not all there
#define LATER 0x10000			//ds_sync: the list can wait
#define GAME 0x20000			//and the clock settings until the game saves something, or Satoru's menu opens
#define FAILED 0x80			//ds.hold: because the SD card did not take something
#define WORKS 3				//ds.score: from here on it is work data
#define LONG 6				//and from here on
#define STAYS 8				//for so many rounds after its last change
#define OWNER 8				//configdata.sram_checksum
#define SUM_00 0xD734A326		//ds_sum of a sector full of 00, or FF
#define SUM_FF 0x95826BB8

int flash_read(u32 sector, u32 offset, u8 *to, u32 size);	//directsave.s
int flash_write_sector(u32 sector, const u8 *from);
int on_stack(int (*f)(u32), u8 *sp, u32 arg);			//timeout.s
#if DS_BACKGROUND
//In the running game a second program (the thread) writes to the SD card: ds_sync on STACK. SuperFW's function takes 91 ms for a sector, and it
//does not come back before that. But it switches interrupts off for each single access to the card only, and the ROM is there again when they
//are on; it counts how often it has asked the card, not the time; and an SD card's clock may stop at any time. So it can be left alone for as
//long as it takes: the thread goes on while Satoru waits for the GBA's next picture (lcd.s waitframe2), for LINES in each frame at least.
//Timer 2 ends that.
//GBA SRAM has SuperFW's 24 bytes in it meanwhile, which say where the file is on the card, and it reads them more than once: with others there
//it would write somewhere else. So nobody but the thread may write to GBA SRAM. The game's writes to its cart RAM go to EWRAM only
//(ds_frozen_W), and the file gets GBA SRAM as it was when the thread began: all of it is of one moment. What has changed since then
//follows at its end. Whoever else needs GBA SRAM, its copy or the EWRAM behind that calls ds_wait first.
typedef struct				//of the thread, at the top of its stack (directsave.s)
{
	u32 r[15];
	u32 pc, cpsr;
	u32 sp;				//the game's
	int result;
	u32 pad;
} ds_context;
int ds_go(ds_context *t, u32 ticks);	//directsave.s: the thread goes on for so long (x 64 cycles; 0: to its end). 1: it is through
void ds_over(void);
u32 ds_writer(u32 writer);
void ds_follow(u8 *sram, const u8 *now, u32 size);
EWRAM_BSS ds_context *ds_running;	//directsave.s
extern u8 ds_frozen_W[];
//SuperFW has a menu of its own that comes up in the running game (L+R+START): it gets the interrupts first. A state made there does not have
//GBA SRAM, but config, which says where the file was then: some other day, some other file can be there. And what Satoru knows of
//the file is as old, too. So ds_init takes the interrupts back. Satoru has a menu, states and Exit itself
void ds_vector(void);
#define THREAD ((ds_context*)(STACK - sizeof(ds_context)))
#define LINES 24			//of 228: it gets so many in each frame, whatever the game leaves over,
#define MORE 72				//and so many when it is not through after 2 seconds: 8 sectors took 20 seconds in a game that leaves nothing over
enum { DS_IDLE, DS_RUNS, DS_THROUGH };	//ds.back
#endif
#if DS_MEND
void ds_write(u32 *at, u32 *ram);	//directsave.s
#endif
u32 ds_sum(const u8 *p, u32 size);				//directsave.s
u32 ds_fields(const u8 *p, u16 *seen, u32 *sum);
u32 ds_scratch(void);						//sram.c
int autosave_said(void);
extern u8 autosave_count;
int menu_stack(int (*f)(u32), u32 arg);
int using_flashcart(void);
void full_leave(void);
void drawtext_primary(int row, const char *text, int light);	//pocketnes_text.c: on the page that shows, on the other one
void drawtext_secondary(int row, const char *text, int light);
extern u8 sram_toggled_frame, sram_live32, mbc30_raw, rom_preview, autosave_early, language;
extern u32 save_start, EMUinput;
extern int totalstatesize;
extern u8 *sram_copy;

typedef struct			//of a list of saves
{
	u32 owner;		//whose cart RAM is live behind it (configdata.sram_checksum), or 0
	u32 sum;		//of all that is in it, but for the owner's packed cart RAM, which is older than the live one
	u32 rtc;		//and of its clock settings
	u16 end;		//what it takes
	u8 area;		//where the live cart RAM is: the first sector, and << 4 how many. 0: nobody's
	u8 own;			//its packed one is there
} ds_list;

typedef struct			//HEAD
{
	u32 magic, mask;	//mask: these sectors (bits) are to be written, in this order. Their data:
	u32 from;		//the first one's sector, and so on
	u32 old[16], now[16];	//the sums of all sectors before and then. 0: not known
	u32 check;		//ds_sum of all this, with 0 here
	u32 zero[4];		//(it takes multiples of 32 bytes)
} ds_head;
#define HEAD_MAGIC 0x314A5344	//"DSJ1"

EWRAM_BSS struct		//(timeout.s looks at the first 8 bytes: is there something to do?)
{
	u8 on;			//2: the player has not pressed anything since the game started (timeout.s: then every frame)
	u8 wait;		//frames until all of the cart RAM is looked at
	u8 fast;		//that is now: a sector in each frame, not in every 16th
	u8 still;		//frames until the game has left its cart RAM's switch alone for QUIET
	u16 mark;		//Satoru's own code has written to GBA SRAM
	u8 hold;		//x 64 frames until mark is looked at again. FAILED: the SD card did not take it
	u8 toggled;		//sram_toggled_frame as it was
	u8 found;		//wait is there because something had changed. 0: the game switched it on or off
	u8 part;		//the next sector
	u8 moving;		//something has changed since the last time all of it was looked at
	u8 gap;			//so often it wrote without a calm minute in between
	u8 live;		//which part of GBA SRAM is the game's cart RAM
	u8 warned;		//the player knows that the SD card takes nothing. 2: and that all is lost if they leave
	u8 toggles;		//frames in which it was switched on or off, without QUIET ones in between
#if DS_BACKGROUND
	u8 unsaid;		//Satoru's menu opens, and the SD card has taken nothing
#endif
	u16 last;		//when it wrote (x 16 frames)
	u16 busy;		//when the player was told
	u16 began;		//when toggles was 0
	u16 newsat;		//and news,
	u16 calm;		//and when that has changed last
	u8 failed;		//so often in a row the SD card has taken nothing
	u8 lost;		//sectors of the cart RAM that are not in the file because of that (bits), though done says so
	u8 used;		//and so many of JOURNAL are needed until it works again,
	u8 torn;		//the game was still writing when it went into the file last
	u8 active;		//the same for all of the cart RAM: from WORKS on the game uses it all the time
	u8 stir;		//something has changed in this round
	u8 wrote;		//ds_put has, since ds_run was called
#if DS_BACKGROUND
	u8 back;		//the thread
	u8 where;		//what if it could not write (directsave.h)
	u8 spare;		//GBA lines that the game has left over in this frame
	u8 rtc_new;		//the clock settings have changed meanwhile
	u8 nokey;		//the player has not pressed anything since the game started
	u16 started;		//the thread (frames)
	u32 mask;		//what the thread was to write
	u32 writer;		//what wrote the cart RAM before ds_frozen_W
	u32 config2[CONFIG_WORDS];	//config once more, inverted
#endif
	u16 open;		//as HEAD may say that these are to be written (bits)
	const u8 *rom;		//the game, and its ds_scratch
	u32 scratch;
	ds_list list;		//what the file has
	u32 sd[16];		//the sectors' sums as they are in the file
	u16 seen[256];		//those of the cart RAM's fields of 128 bytes, as they were seen last
	u32 done[8];		//its sectors', as they went into the file
	u32 here[8];		//and as they are now
	u32 rest[2];		//done without what is only work data (ds_scratch)
	u32 news[8];		//fields that have changed since then (bits), but for work data,
	u32 late[8];		//with it,
	u32 with[8];		//the work data that has changed since newsat,
	u32 moved[8];		//and what has since the last ds_round
	u32 work[8];		//which fields are work data:
	u8 score[256];		//they change in most rounds of 128 frames (one more for each that has a change, one less for each that has not)
	u32 config[CONFIG_WORDS];
} ds_state;
#define ds ds_state
#if DS_BACKGROUND
typedef char ds_back_at[__builtin_offsetof(__typeof__(ds_state), back) == DS_BACK ? 1 : -1];
#endif

static const char *const ds_txt[5][7] = {	//(in the middle of the 30 columns; the first is drawn at 1)
	{ "         Not saved!", " The SD card takes no data.", " Please do not switch off,", "    Satoru keeps trying.",
		"         (A) Go on", "         Now saved:", "   all is on the SD card." },
	{ "     Nicht gespeichert!", " SD-Karte nimmt nichts an.", "  Bitte nicht ausschalten,", " Satoru versucht es weiter.",
		"         (A) Weiter", "     Jetzt gespeichert:", "alles ist auf der SD-Karte." },
	{ "        No guardado!", "   La SD no acepta datos.", "   No apagues la consola,", "  Satoru sigue intentando.",
		"         (A) Seguir", "      Ahora guardado:", "todo esta en la tarjeta SD." },
	{ "      Non sauvegarde !", " La carte SD ne repond pas.", " N'eteignez pas la console,", "   Satoru essaie encore.",
		"       (A) Continuer", "        Sauvegarde :", " tout est sur la carte SD." },
	{ "        Non salvato!", "  La SD non accetta dati.", "  Non spegnere la console,", "   Satoru riprova ancora.",
		"         (A) Avanti", "        Ora salvato:", " tutto e' sulla scheda SD." },
};

void ds_touch(u32 at, int size)	//sram.c has written there
{
	ds.mark = 1;
}

void ds_bytecopy(u8 *to, u8 *from, int size)	//sram.c's bytecopy
{
#if DS_BACKGROUND
	if ((u32)to >> 24 == 0x0E || (u32)from >> 24 == 0x0E)
	{
		ds_wait();
	}
#endif
	bytecopy(to, from, size);
	if ((u32)to >> 24 == 0x0E)
	{
		ds_touch((u32)to, size);
	}
}

void ds_memset8(u8 *to, u8 value, int size)	//and its memset8
{
#if DS_BACKGROUND
	if ((u32)to >> 24 == 0x0E)
	{
		ds_wait();
	}
#endif
	memset8(to, value, size);
	if ((u32)to >> 24 == 0x0E)
	{
		ds_touch((u32)to, size);
	}
}

static int ds_get(int sector)	//into WORK. 0: an error, three times
{
	int i;
	for (i = 0; i < 3 && flash_read(sector, 0, WORK, SECTOR); i++);
	return i < 3;
}

#if DS_BACKGROUND
static int ds_sure(void)	//SuperFW's 24 bytes are in GBA SRAM as they were at the start: without that nothing is written
{
	vu8 *sram = SRAM + CONFIG;
	u32 w, sum = 0;
	int i;
	for (i = 0; i < CONFIG_WORDS; i++, sram += 4)
	{
		w = sram[0] | sram[1] << 8 | sram[2] << 16 | (u32)sram[3] << 24;
		sum ^= w;
		if (w != ds.config[i] || w != ~ds.config2[i])
		{
			return 0;
		}
	}
	return !sum;
}

#endif
static int ds_put(int sector)	//WORK into the file. 0: an error, twice
{
	u32 own[CONFIG_WORDS];
	int error;
#if DS_BACKGROUND
	if (!ds.back)
#endif
	REG_SGCNT0_L = 0;		//(a note would hang)
	bytecopy((u8*)own, SRAM + CONFIG, sizeof(own));
	bytecopy(SRAM + CONFIG, (u8*)ds.config, sizeof(own));
#if DS_BACKGROUND
	error = (!ds_sure() || flash_write_sector(sector, WORK)) && (!ds_sure() || flash_write_sector(sector, WORK));
#else
	error = flash_write_sector(sector, WORK) && flash_write_sector(sector, WORK);
#endif
	bytecopy(SRAM + CONFIG, (u8*)own, sizeof(own));
	ds.wrote = 1;
	return !error;
}

static u32 ds_hash(u32 h, const u8 *p, u32 size)	//(size: a multiple of 4)
{
	u32 whole = size & ~31;
	if (whole)
	{
		h = (h ^ ds_sum(p, whole)) * 0x85EBCA77;
	}
	for (; whole < size; whole += 4)
	{
		h = ((h >> 15 | h << 17) ^ *(u32*)(p + whole)) * 0x85EBCA77;
	}
	return h;
}

static u32 ds_bytes(const u8 *p, int size)
{
	u32 h = 0x9E3779B1;
	for (; size; size--)
	{
		h = (h ^ *p++) * 0x01000193;
	}
	return h;
}

//What a list of saves (in EWRAM) has in it. older: the live cart RAM in the file is this one's: of its packed one only that it is there
//counts (PC programs look for it). If it is no list, or a damaged one, all of it may be needed
static void ds_scan(const u8 *list, u32 older, ds_list *l)
{
	const stateheader *e = NULL;
	u32 at, size, limit = 0xE000, h = 0x9E3779B1;
	configdata cfg;
	l->owner = l->sum = l->end = l->area = l->rtc = l->own = 0;
	if (*(u32*)list >> 1 != 0x57A731D8 >> 1)
	{
		return;
	}
	for (at = 4; at + 4 <= limit; at += size)
	{
		e = (const stateheader*)(list + at);
		size = e->size;
		if (size == 0)
		{
			break;
		}
		if (size < 16 || (size & 3) || at + size > limit)
		{
			l->end = limit;
			return;
		}
		if (e->type == 2)	//CONFIGSAVE
		{
			memset(&cfg, 0, sizeof(cfg));
			memcpy(&cfg, e, size < sizeof(cfg) ? size : sizeof(cfg));
			l->owner = cfg.sram_checksum;
			l->area = !l->owner ? 0 : cfg.live_sram ? 8 << 4 | 8 : 2 << 4 | 14;
			cfg.sram_checksum = cfg.live_sram = 0;
			l->rtc = ds_bytes((u8*)cfg.reserved4 + 4, RTC_SLOTS_SIZE);
			memset(cfg.reserved4 + 4, 0, RTC_SLOTS_SIZE);
			h = ds_hash(h, (u8*)&cfg, sizeof(cfg));
		}
		else if (e->type != 1 || !older || e->checksum != older)
		{
			h = ds_hash(h, (const u8*)e, size);
		}
		else
		{
			l->own = 1;
		}
	}
	l->sum = h + l->own;
	l->end = at + 8;
}

//The GBA was switched off while ds_save wrote the sectors to their places: those that are not there yet. Only if the file is as
//ds_save has left it: some of them are there, the next one is anything, the rest and all others are as before. If not, someone has
//changed it since then. 0: an error
static int ds_redo(void)
{
	ds_head h;
	u32 sum, missing = 0;
	int i, from, changed = 0;
	if (!ds_get(HEAD))
	{
		return 0;
	}
	memcpy(&h, WORK, sizeof(h));
	sum = h.check;
	h.check = 0;
	if (h.magic != HEAD_MAGIC || sum != ds_sum((u8*)&h, sizeof(h)))
	{
		return 1;
	}
	for (i = 0, from = h.from; i < 16; i++)
	{
		if (h.mask >> i & 1)
		{
			if (!ds_get(from++))
			{
				return 0;
			}
			if (ds_sum(WORK, SECTOR) != h.now[i])
			{
				return 1;
			}
		}
		if (!ds_get(i))
		{
			return 0;
		}
		sum = ds_sum(WORK, SECTOR);
		if (!(h.mask >> i & 1))
		{
			changed += h.now[i] && sum != h.now[i] ? 2 : 0;
		}
		else if (sum == h.now[i])
		{
			changed += missing && h.old[i] && sum != h.old[i] ? 2 : 0;
		}
		else
		{
			changed += h.old[i] && sum != h.old[i];
			missing |= 1 << i;
		}
	}
	for (i = 0, from = h.from; i < 16 && changed < 2; i++)
	{
		if (missing >> i & 1 && (!ds_get(from) || !ds_put(i)))
		{
			return 0;
		}
		from += h.mask >> i & 1;
	}
	memset(WORK, 0, SECTOR);
	return ds_put(HEAD);
}

//Too many errors have used up JOURNAL: what HEAD says has to be there before new data go to the same sectors. 0: an error
static int ds_finish(void)
{
	u32 own[CONFIG_WORDS];
	int r;
	bytecopy(STASH, SRAM, SECTOR);		//(SuperFW's function reads through it)
	bytecopy((u8*)own, SRAM + CONFIG, sizeof(own));
	bytecopy(SRAM + CONFIG, (u8*)ds.config, sizeof(own));
	r = ds_redo();
	bytecopy(SRAM + CONFIG, (u8*)own, sizeof(own));
	bytecopy(SRAM, STASH, SECTOR);
	return r;
}

static int ds_load(u32 unused)	//(on_stack) 1: GBA SRAM is as the file
{
	u32 tail[CONFIG_WORDS];
	int i, sector;
	if (!ds_redo())
	{
		return 0;
	}
	for (i = 1; i <= 16; i++)
	{
		sector = i & 15;	//the first one last: SuperFW's function has its buffer there
		if (!ds_get(sector))
		{
			return 0;
		}
		ds.sd[sector] = ds_sum(WORK, SECTOR);
		if (sector == 15)
		{
			memcpy(tail, WORK + (CONFIG & (SECTOR - 1)), sizeof(tail));	//(as long as it reads, SuperFW's have to be there)
			bytecopy(SRAM + sector * SECTOR, WORK, SECTOR - sizeof(tail));
		}
		else
		{
			bytecopy(SRAM + sector * SECTOR, WORK, SECTOR);
		}
	}
	bytecopy(SRAM + CONFIG, (u8*)tail, sizeof(tail));
	bytecopy(ewram_start, SRAM, 0xE000);	//(where sram_copy will be)
	ds_scan(ewram_start, 0, &ds.list);
	ds_scan(ewram_start, ds.list.owner, &ds.list);
	memset(ewram_start, 0, 4);		//(getsram has to read it itself)
	return 1;
}

int ds_init(void)	//at the start, before anything reads GBA SRAM. 0: the file can not be read
{
	u32 sum = 0;
	int i;
	bytecopy((u8*)ds.config, SRAM + CONFIG, sizeof(ds.config));
	ds.config[5] &= 0x00FFFFFF;	//(set while SuperFW is at the SD card)
	for (i = 0; i < CONFIG_WORDS; i++)
	{
		sum ^= ds.config[i];
	}
	if (ds.config[0] != CONFIG_MAGIC || sum != 0 || ds.config[3] != 0x20000 || *(vu16*)((u32)flash_write_sector & ~1) == 0x2001)
	{
		return 1;
	}
#if DS_BACKGROUND
	for (i = 0; i < CONFIG_WORDS; i++)
	{
		ds.config2[i] = ~ds.config[i];
	}
#endif
	ds.on = on_stack(ds_load, STACK, 0);
#if DS_BACKGROUND
	ds_vector();
#endif
	return ds.on;
}

static int ds_changed(int i)	//sector i into WORK. Its sum, or 0: the file has it so
{
	u32 sum;
	bytecopy(WORK, SRAM + i * SECTOR, SECTOR);
	sum = ds_sum(WORK, SECTOR);
	if (sum == ds.sd[i] || (sum == SUM_00 && ds.sd[i] == SUM_FF && i * SECTOR >= totalstatesize + 16 && i < save_start >> 12))
	{
		return 0;	//(or sram.c has cleared what is behind the list, and in a new file nothing was there: 12 sectors)
	}
	return sum;
}

//These sectors (bits) into the file. What the file does not need up to now, behind its list, goes to its place at once. The rest all at
//once: first into the file's second half, with HEAD last, then to its place, then HEAD goes. So all of it is the old one or the
//new one, wherever the GBA is switched off: the list of saves as well as what the game has saved. 0: an error, -1: more than ROOM
static int ds_save(u32 only)
{
	ds_head h;
	u32 sum, mask = only | ds.open;
	int i, n = 0, first = ds.list.area & 15;
	memset(&h, 0, sizeof(h));
	for (i = 0; i < 16; i++)
	{
		if (!(mask >> i & 1) || !(sum = ds_changed(i)))
		{
			continue;
		}
		if (i && !ds.open && !mbc30_raw && i * SECTOR >= ds.list.end && !(ds.list.area && i >= first && i < first + (ds.list.area >> 4)))
		{
			ds.sd[i] = 0;
			if (!ds_put(i))
			{
				return 0;
			}
			ds.sd[i] = sum;
			continue;
		}
		if (ds.used + n == ROOM)
		{
			if (!ds.used)
			{
				return -1;
			}
			if (!ds_finish())
			{
				return 0;
			}
			for (i = 0; i < 16; i++)
			{
				ds.sd[i] = ds.open >> i & 1 ? 0 : ds.sd[i];
			}
			ds.used = ds.open = 0;
			return ds_save(mask);
		}
		if (!ds_put(JOURNAL + ds.used + n))
		{
			return 0;
		}
		n++;
		h.mask |= 1 << i;
		h.now[i] = sum;
	}
	if (n)
	{
		h.magic = HEAD_MAGIC;
		h.from = JOURNAL + ds.used;
		for (i = 0; i < 16; i++)
		{
			h.old[i] = ds.sd[i];
			if (!(h.mask >> i & 1))
			{
				h.now[i] = ds.sd[i];
			}
		}
		h.check = ds_sum((u8*)&h, sizeof(h));
		memset(WORK, 0, SECTOR);
		memcpy(WORK, &h, sizeof(h));
		ds.used += n;		//(if there is an error from here on, until HEAD is another one)
		ds.open = h.mask;
		if (!ds_put(HEAD))
		{
			return 0;
		}
		for (i = 0; i < 16; i++)
		{
			if (h.mask >> i & 1)
			{
				bytecopy(WORK, SRAM + i * SECTOR, SECTOR);
				ds.sd[i] = 0;
				if (!ds_put(i))
				{
					return 0;
				}
				ds.sd[i] = h.now[i];
			}
		}
	}
	if (ds.used)
	{
		memset(WORK, 0, SECTOR);
		if (!ds_put(HEAD))
		{
			return 0;
		}
		ds.used = ds.open = 0;
	}
	return 1;
}

//All 16 sectors have changed, and the file needs each of them as it was (a full list): one more than ROOM. The same game: first
//its cart RAM, then the list. Another one: first the list, in which the last game's cart RAM is packed now, but as if the live one
//were nobody's, then that, then whose it is
static int ds_parts(const ds_list *now)
{
	u32 owner, nobody = 0, live = ((1 << (now->area >> 4)) - 1) << (now->area & 15);
	int at, r;
	if (now->owner == ds.list.owner && now->area == ds.list.area)
	{
		return ds_save(live) > 0 && ds_save(0xFFFF & ~live) > 0;
	}
	for (at = 4; ((stateheader*)(sram_copy + at))->type != 2; at += ((stateheader*)(sram_copy + at))->size);	//CONFIGSAVE
	at += OWNER;
	bytecopy((u8*)&owner, SRAM + at, 4);
	bytecopy(SRAM + at, (u8*)&nobody, 4);
	r = ds_save(0xFFFF & ~live);
	if (r > 0)
	{
		ds.list.owner = ds.list.area = 0;
		ds.list.end = now->end;
		r = ds_save(live);
	}
	bytecopy(SRAM + at, (u8*)&owner, 4);
	return r > 0 && ds_save(1 << (at >> 12)) > 0;
}

//What has changed into the file. mask: sectors of the live cart RAM to be looked at (bits). The list only if there is something in
//it that the file does not have: the live cart RAM's packed copy does not count, nor that Satoru's menu has given it free: it is
//in the file as it was live. Returns 1: done, there was something, 2: an error, 4: there is something, but it can wait
static int ds_sync(u32 mask)
{
	ds_list now;
	int first, all, clock, r;
	if (!mbc30_raw && sram_copy)
	{
		ds_scan(sram_copy, ds.list.owner, &now);
		now.rtc = ds_bytes(rtc_slots, RTC_SLOTS_SIZE);	//(rtc_store_config writes them past sram_copy)
		first = now.owner && (now.owner != ds.list.owner || now.area != ds.list.area);
		all = first || ds.open || (ds.lost && !now.owner);	//(the last: Satoru's menu has packed what the file should have as live)
		clock = now.rtc != ds.list.rtc && ((mask & 0xFFFF) || !(mask & GAME));
		if (all || clock || now.sum != ds.list.sum)
		{
			if ((mask & LATER) && !all && now.own <= ds.list.own)	//(a new game's first one: PC programs look for it)
			{
				return 4;
			}
			r = ds_save(0xFFFF);
			if (r == 0 || (r < 0 && !ds_parts(&now)))
			{
				return 2;
			}
			ds_scan(sram_copy, now.owner, &ds.list);
			ds.list.rtc = now.rtc;
			ds.mark = 0;
			return 1;
		}
		if (!now.owner)
		{
			mask = 0;
		}
	}
	ds.mark = 0;
	mask &= 0xFFFF;
	r = !mask ? 0 : ds_save(mask);
	if (r < 0)			//(a game with 64 KB of cart RAM, and all of it is new)
	{
		r = ds_save(mask & 0xFF) > 0 && ds_save(mask & 0xFF00) > 0;
	}
	return !mask ? 0 : r ? 1 : 2;
}

static int ds_tell(u32 what)	//where (directsave.h), and 8: now it has worked
{
	const char *const *text = ds_txt[language < 5 ? language : 0];
	u32 key, old = ~REG_P1;
	int i, game = (what & 7) != DS_MENU;
	if (game)		//(as quicksave)
	{
		ui_border_visible |= 1;
		full_leave();
		ui_y = 0;
		ui_x = 256;
		cls(3);
		make_ui_visible();
		move_ui();
	}
	cls(3);
	for (i = 0; i < 5; i++)
	{
		if (!(what & 8) || i < 2 || i == 4)
		{
			(game ? drawtext_secondary : drawtext_primary)(i == 0 ? 6 : i == 4 ? 13 : 7 + i, text[what & 8 && i < 2 ? 5 + i : i], 0);
		}
	}
	if (game)
	{
		scrolll(1);
	}
	do
	{
		waitframe();
		key = ~REG_P1 & ~old & A_BTN;
		old = ~REG_P1;
	} while (!key);
	while (~REG_P1 & key)
	{
		waitframe();
	}
	if (game)
	{
		scrollr(2);
	}
	cls(3);
	if (game)
	{
		make_ui_invisible();
	}
	return 0;
}

static void ds_written(u32 now, u32 since)
{
	if (ds.wrote)
	{
		ds.gap = since >= MINUTE ? 0 : ds.gap < 16 ? ds.gap + 1 : 16;
		ds.last = now;
	}
}

//ds_sync has returned r: 2: it is tried again later, and the player is told (where: directsave.h). Returns r, and 8: there was a message
static inline __attribute__((always_inline)) int ds_ran(int r, u32 mask, u32 first, int where)
{
	if (r == 2)
	{
		ds.mark |= mbc30_raw ? mask : 1;
		ds.lost = mbc30_raw ? 0 : (mask & 0xFFFF) >> first;
		ds.hold = FAILED | 3 << ds.failed;	//again after 3, 6, 12, 24 and 48 seconds, then every 96
		ds.failed += ds.failed < 5;
		if (where >= DS_SAVE || (where == DS_GAME && !ds.warned))
		{
			ds.warned |= 1;
			ds.busy = frametotal >> 4;
			menu_stack(ds_tell, where);
			r |= 8;
		}
	}
	else if (r != 4)
	{
		ds.hold = ds.failed = ds.lost = 0;
		if (ds.warned && where != DS_QUIET)
		{
			ds.warned = 0;
			menu_stack(ds_tell, where | 8);
			r |= 8;
		}
	}
	return r;
}

static int ds_run(u32 mask, int where)
{
#if DS_BACKGROUND
	ds_wait();
#endif
	u32 sound = REG_SGCNT0_L, first = ds.live & 15;
	int r;
	mask |= ds.lost << first | (where == DS_GAME || where == DS_SAVE ? GAME : 0);
	ds.wrote = 0;
	r = (u32)__builtin_frame_address(0) < 0x3000000 ? ds_sync(mask) : on_stack(ds_sync, STACK, mask);
	REG_SGCNT0_L = sound;		//(ds_put)
	return ds_ran(r, mask, first, where);
}

#if DS_BACKGROUND
static int ds_thread(u32 mask)
{
	int i, first = ds.live & 15, r = ds_sync(mask);
	if (ds.writer)
	{
		REG_IME = 0;		//(both: ds_layout may come in between)
		ds_writer(ds.writer);	//what the game writes goes to GBA SRAM again. And what it has written meanwhile:
		ds.writer = 0;
		REG_IME = 1;
		for (i = 0; i < ds.live >> 4; i++)
		{
			if (r != 1 || !(mask >> (first + i) & 1) || ds_sum(XGB_SRAM + i * SECTOR, SECTOR) != ds.sd[first + i])	//(else it is as the file)
			{
				ds_follow(SRAM + (first + i) * SECTOR, XGB_SRAM + i * SECTOR, SECTOR);
			}
		}
	}
	return r;
}

static void ds_start(u32 mask, int where, int n)	//the thread is to do ds_run. n: as ds_area
{
	ds_context *thread = THREAD;
	mask |= ds.lost << (ds.live & 15) | GAME;
	ds.mask = mask;
	ds.where = where;
	ds.wrote = 0;
	ds.spare = 0;
	ds.started = frametotal;
	ds.writer = n ? ds_writer((u32)ds_frozen_W) : 0;
	thread->r[0] = mask;
	thread->r[13] = (u32)thread;
	thread->r[14] = (u32)ds_over;
	thread->pc = (u32)ds_thread & ~1;
	thread->cpsr = 0x1F | ((u32)ds_thread & 1) << 5;
	ds.back = DS_RUNS;
}

static void ds_goes_on(u32 lines)
{
	if (ds_go(THREAD, lines * 77 / 4))	//(1232 cycles a line)
	{
		ds.back = DS_THROUGH;
	}
}

void ds_spare(int lines)	//lcd.s waitframe2, while the thread is there: so many lines until the GBA's VBlank
{
	ds.spare = lines;
	if (ds.back == DS_RUNS && lines > 2)
	{
		ds_goes_on(lines - 1);	//(the first one is not whole any more, and what Satoru draws after the VBlank has to begin with it)
	}
}

static int ds_ended(int where)	//ds.back is DS_THROUGH. Returns as ds_run
{
	u32 now = frametotal >> 4;
	int r;
	ds.back = DS_IDLE;
	if (ds.rtc_new)
	{
		ds.rtc_new = 0;
		rtc_store_config();
	}
	r = ds_ran(THREAD->result, ds.mask, ds.live & 15, where);
	if ((r & 7) == 1)
	{
		ds_written(now, (u16)(now - ds.last));
	}
	return r;
}

void ds_wait(void)	//for whoever needs GBA SRAM, sram_copy or the EWRAM behind it, or stops the game: first what runs has to be through
{
	if (ds.back == DS_RUNS)
	{
		u32 sound = REG_SGCNT0_L;
		REG_SGCNT0_L = 0;		//(a note would hang: the game stands still now)
		ds_go(THREAD, 0);
		REG_SGCNT0_L = sound;
		ds.back = DS_THROUGH;
	}
	if (ds.back == DS_THROUGH)
	{
		ds_ended(DS_QUIET);
	}
}

int ds_rtc(void)	//sram.c rtc_store_config. 1: not now, ds_ended does it
{
	return ds.back == DS_IDLE ? 0 : (ds.rtc_new = 1);
}

void ds_layout(int ready)	//layout.c: it moves the routine that writes the cart RAM. 1: it has
{
	if (ds.writer)
	{
		if (ready)
		{
			ds.writer = ds_writer((u32)ds_frozen_W);
		}
		else
		{
			ds_writer(ds.writer);
		}
	}
}
#endif

#if DS_MEND
//SuperFW's patches, if the player lets it look for them itself: each word 04000204 is WAITCNT's address for it, if something before it can be read as an
//instruction that loads it, and becomes 0. So it should be in Satoru. But it looks through the game behind it as well, and there it is data: these
//(of 3345 games), as they are before the word, and behind it. They get it back
static const u32 ds_mends[][3] = {
	{ 0x0046C4, 0x00030401, 0x01040002 },	//Shrek - Fairy Tale Freakdown (UE)
	{ 0x0228EC, 0x03040402, 0x00100400 },	//Spiritual Warfare (U) (Unl)
	{ 0x036A98, 0x01004B00, 0x04000200 },	//Mary-Kate & Ashley - Crush Course (UE)
	{ 0x036CD0, 0x01004B01, 0x00004C00 },	//Mary-Kate & Ashley - Crush Course (UE)
	{ 0x036D68, 0x01004B00, 0x04007C00 },	//Mary-Kate & Ashley - Crush Course (UE)
	{ 0x03ADF0, 0x060D9FFD, 0x40C09880 },	//Pit Fighter (U)
	{ 0x057560, 0xF0FF0008, 0xF9FF0004 },	//Zelda, Oracle of Seasons (E), (U)
	{ 0x05759C, 0x000004F9, 0x06040004 },	//Zelda, Oracle of Seasons (E), (U)
	{ 0x05B698, 0x000004FF, 0x06040004 },	//Zelda, Oracle of Ages (J)
	{ 0x05B83C, 0x000004F3, 0x06040004 },	//Zelda, Oracle of Ages (E)
	{ 0x05B934, 0x000004FF, 0x06040004 },	//Zelda, Oracle of Ages (U)
	{ 0x0A1098, 0x4B4D4D4D, 0x046B6A04 },	//Front Line - The Next Mission (J), Sgt. Rock (U)
	{ 0x0A10DC, 0x8B04044B, 0x4D6D6C69 },	//Front Line - The Next Mission (J), Sgt. Rock (U)
	{ 0x0AA7E8, 0x41FF00FF, 0x4A000000 },	//Force 21 (U)
	{ 0x0F556C, 0x00020200, 0x08020004 },	//Konchuu Hakase 2 (J)
	{ 0x16D280, 0x02040000, 0x01040104 },	//In the Dark 2 (World), v1.1, v1.2, v1.4
	{ 0x1D995C, 0x0102D8B4, 0x0813000C },	//DT - Lords of Genomes (J)
	{ 0x1EDD1C, 0x01060000, 0x00000000 },	//Mon-Colle-Knight GB (J)
};

u8 *ds_mend(u8 *rom)	//cart.s loadcart, before anything is taken from the game. Returns rom
{
	u32 i, *at;
#if DS_BACKGROUND
	ds_wait();
#endif
	for (i = 0; i < sizeof(ds_mends) / sizeof(ds_mends[0]); i++)
	{
		at = (u32*)(rom + ds_mends[i][0]);
		if (!at[0] && at[-1] == ds_mends[i][1] && at[1] == ds_mends[i][2])
		{
			ds_write(at, (u32*)WORK);
		}
	}
	return rom;
}

#endif
//So many sectors of GBA SRAM from *base on are the game's cart RAM (with a battery). 8 KB for whatever has not 32 (cart.s sramwptr), also
//for a header that says none (Harry Potter (Unl))
static int ds_area(int *base)
{
	int n = !using_flashcart() || !(g_cartflags & 2) ? 0 : sram_live32 ? 8 : g_sramsize != 3 ? 2 : 0;
	*base = sram_live32 ? 8 : save_start >> 12;
	if (romstart != ds.rom)
	{
		ds.rom = romstart;
		ds.scratch = ds_scratch();
		ds.live = 0;
	}
	if (n && (*base | n << 4) != ds.live)
	{
		ds.live = *base | n << 4;
		ds.part = ds.moving = ds.lost = 0;
#if DS_BACKGROUND
		ds.nokey = 1;
#else
		ds.on = 2;
#endif
		ds.active = 0;
		memset(ds.news, 0, sizeof(ds.news));
		memset(ds.late, 0, sizeof(ds.late));
		memset(ds.moved, 0, sizeof(ds.moved));
		memset(ds.work, 0, sizeof(ds.work));
		memset(ds.score, 0, sizeof(ds.score));
		memset(ds.done, 0, sizeof(ds.done));
		memset(ds.rest, 0, sizeof(ds.rest));
	}
	return n;
}

static u32 ds_rest(const u8 *p, int i)	//the sum of sector i of the cart RAM without what is only work data there
{
	u32 front = i == 0 ? ds.scratch & 0xFFF : 0, back = i == 1 ? ds.scratch >> 16 & 0xFFF : 0;
	return ds_sum(p + front, SECTOR - front - back);
}

static int ds_bits(const u32 *mask)	//how many are set
{
	u32 v;
	int i, n = 0;
	for (i = 0; i < 8; i++)
	{
		v = mask[i];
		v -= v >> 1 & 0x55555555;
		v = (v & 0x33333333) + (v >> 2 & 0x33333333);
		n += ((v + (v >> 4)) & 0x0F0F0F0F) * 0x01010101 >> 24;
	}
	return n;
}

static void ds_news(int i, u32 bits)
{
	if (!ds_bits(ds.news))
	{
		ds.newsat = frametotal >> 4;
		memset(ds.with, 0, sizeof(ds.with));
	}
	ds.news[i] |= bits;
}

static u32 ds_look(int i)	//at sector i of the cart RAM: what has changed since the last time? Its sum
{
	u32 sum, bits = ds_fields(XGB_SRAM + i * SECTOR, ds.seen + i * 32, &sum), news = bits & ~ds.work[i];
	if (bits)
	{
		ds.stir = 1;
		ds.moved[i] |= bits;
		ds.late[i] |= bits;
		if (news)
		{
			ds_news(i, news);
			ds.calm = frametotal >> 4;
			ds.moving = 1;
		}
		ds.with[i] |= bits & ds.work[i];
	}
	return sum;
}

static void ds_note(u32 mask, int n)	//these sectors of the cart RAM (bits) are in the file now, or ds.lost
{
	int i;
	for (i = 0; i < n; i++)
	{
		if (mask >> i & 1)
		{
			ds.done[i] = ds_look(i);
			ds.news[i] = ds.late[i] = 0;
			if (i < 2)
			{
				ds.rest[i] = ds_rest(XGB_SRAM + i * SECTOR, i);
			}
		}
	}
}

static u32 ds_due(int n)	//those that are not (bits). 0 if only Pokemon's work data has changed
{
	u32 due = 0;
	int i, real = 0;
	for (i = 0; i < n; i++)
	{
		if (ds_look(i) != ds.done[i])
		{
			due |= 1 << i;
			real |= i > 1 || ds_rest(XGB_SRAM + i * SECTOR, i) != ds.rest[i];
		}
	}
	return real ? due : 0;
}

//All of it, now: Satoru's menu opens or closes, a state is new, the player leaves the game, or the GBA goes to sleep. Returns 1 if
//there was a message, 2 if the SD card takes nothing (3: both)
int ds_all(int where)
{
	int n, base, r;
	u32 due;
	if (!ds.on)
	{
		return 0;
	}
#if DS_BACKGROUND
	ds_wait();
	n = ds_area(&base);
	due = mbc30_raw ? 0xFFFF : (ds.scratch >> 31 ? ds_due(n) : (1 << n) - 1) << base;	//(done is not what the thread has written)
#else
	n = ds_area(&base);
	due = mbc30_raw ? 0xFFFF : ds_due(n) << base;
#endif
	r = ds_run(due, where);
	ds_note((r & 7) == 1 ? 0xFF : due >> base, n);
	return r >> 3 | (r & 2);
}

#if DS_BACKGROUND
//Satoru's menu opens. The first time (open 0) before anything of it is to be seen: all of the cart RAM goes into the file. Then, when it is on the
//screen: a message, if there is one, returned as by ds_all
int ds_menu(int open)
{
	if (!open)
	{
		ds.unsaid = ds_all(DS_QUIET) & 2;
		return 0;
	}
	if (ds.unsaid)
	{
		ds.warned |= 1;
		ds.busy = frametotal >> 4;
		menu_stack(ds_tell, DS_MENU);
		return 3;
	}
	return ds.warned ? ds_all(DS_MENU) : 0;
}

#endif
//The player leaves the game. 0: not yet, the SD card takes nothing (there was a message). If they do it again they may: SuperFW
//can write GBA SRAM into the file, too, as long as it starts no game (its menu for a .sav: Write SRAM to sav)
int ds_leave(void)
{
	int again = ds.warned & 2;
	if (!(ds_all(DS_MENU) & 2))
	{
		return 1;
	}
	ds.warned |= 2;
	return again;
}

//Three times at once, then 4 seconds after the last time, until there is a calm minute. 8 if the game uses its cart RAM all the time
static int ds_soon(u32 since)
{
	return since < (ds.gap < 3 || (ds.torn && ds.gap < 8) ? 0 : ds.active < WORKS ? SECONDS(4) : SECONDS(8));
}

static void ds_round(int i)	//sector i, every 128 frames: in which all of it was looked at
{
	u32 before = ds.work[i], moved = ds.moved[i], work = 0;
	u8 *score = ds.score + i * 32;
	int k, n;
	for (k = 0; k < 32; k++)
	{
		n = score[k] + (moved >> k & 1 ? 1 : score[k] ? -1 : 0);
		if (n >= LONG && (moved >> k & 1))
		{
			n = WORKS + STAYS;
		}
		score[k] = n;
		work |= (n >= WORKS) << k;
	}
	k = i == 0 ? (ds.scratch & 0xFFF) >> 7 : i == 1 ? ds.scratch >> 23 & 0x1F : 0;	//(Pokemon's are always)
	ds.work[i] = work | (i == 0 ? (1 << k) - 1 : k ? ~0 << (32 - k) : 0);
	ds.moved[i] = 0;
	before &= ds.late[i] & ~ds.work[i];	//no longer work data, and not in the file: it may be a save after all
	if (before)
	{
		ds_news(i, before);
		ds.found |= !ds.wait;
		ds.wait = ds.wait ? ds.wait : QUIET;
	}
	if (i == 0)
	{
		ds.active = !ds.stir ? ds.active - (ds.active > 0) : ds.active < 12 ? ds.active + 1 : 12;
		ds.stir = 0;
	}
}

//The game's cart RAM is in EWRAM as well (XGB_SRAM), which is read much faster. A look at a sector of it in every 16th frame (look), so
//at all of it in 2 seconds, whether the game has switched it on or not. And at all of it, a sector in each frame,
//- when the game has left it alone for QUIET frames after it had switched it on or off, as a game does that saves (but some do so all the time:
//  that is not waited for longer than 2 seconds),
//- or QUIET frames after a look has found something new, and once more, until nothing has changed in between, for 4 seconds at most.
//Then what is new goes into the file, all of the cart RAM as it is at that moment. Only a save is a reason for that:
//- Not what a game does before the player has pressed anything: it does the same at its next start.
//- Nor work data: a field of 128 bytes that changes in most rounds. It goes there with the next save, or when it has come to rest, or 30 seconds
//  after the last time: a save can be in such a field, too. (Each time all of the cart RAM goes there, whatever the reason.)
//- Without DS_BACKGROUND the game stands still for it. If it uses its cart RAM all the time then, or more work data than anything else has
//  changed, it is not clear what is a save, and what is no work data has to be calm for 5 seconds, but it does not wait longer than 6.
//- Nor the list of saves, as long as the game's cart RAM is live in GBA SRAM.
//Satoru's menu, Restart, Exit and Sleep write all of it (ds_all).
//Pokemon, and hacks of it: when it says that the game is saved it has to be in the file. So at once, always, and as early as
//the auto save of sram.c packs it (autosave_said, autosave_early). But there are pictures and windows in the cart RAM, too: they
//alone are no reason, and go into the file with the next save.
void ds_frame(int look)	//timeout.s frame_work, if there may be something to do
{
	u32 sum, due, real, now = frametotal >> 4, since = (u16)(now - ds.last);
	int i, n, base, fast, moved, pokemon;
	if (!ds.on || rom_preview)
	{
		return;
	}
	n = ds_area(&base);
	pokemon = ds.scratch >> 31;
#if DS_BACKGROUND
	i = (u16)(frametotal - ds.started) < 120 ? LINES : MORE;
	if (ds.back == DS_RUNS && ds.spare < i)
	{
		ds_goes_on(i - ds.spare + 1);	//the game has left next to nothing over
	}
	ds.spare = 0;
	if (ds.back == DS_THROUGH && (ds_ended(ds.where) & 7) == 4)
	{
		ds.mark = n ? 0 : ds.mark;	//the list has time: until something is saved, or for a second
		ds.hold = n ? ds.hold : 1;
	}
	ds.nokey = pokemon || EMUinput ? 0 : ds.nokey;
	ds.on = ds.nokey || ds.back ? 3 : 1;
#else
	ds.on = pokemon || EMUinput ? 1 : ds.on;
#endif
	if (ds.toggled != sram_toggled_frame)
	{
		ds.toggled = sram_toggled_frame;
		if (!ds.still)
		{
			ds.began = now;
		}
		ds.still = QUIET + 1;
		if (pokemon ? ds.toggles < 60 : (u16)(now - ds.began) < SECONDS(2))
		{
			ds.toggles++;
			ds.wait = QUIET + 1;
			ds.found = ds.fast = ds.part = 0;
		}
	}
	if (ds.still && --ds.still == 0)
	{
		ds.toggles = 0;
	}
	if (ds.hold && !(frametotal & 63) && !(--ds.hold & ~FAILED))
	{
		ds.hold = 0;
	}
	if (pokemon && ds.still && !autosave_count && autosave_said())
	{
		ds.wait = 1;
		ds.found = 0;
	}
	if (ds.wait && (--ds.wait == 0 || (!ds.found && autosave_early > 1 && ds.wait <= autosave_early)))
	{
		ds.wait = 0;
		ds.fast = 1;
		ds.part = ds.moving = 0;
	}
	if (look)
	{
		ds_round(frametotal >> 4 & 7);
	}
	if (mbc30_raw)		//all of GBA SRAM is its cart RAM, and nowhere else (sram.c): slow to read, so two sectors in a frame
	{
		u32 *before = (u32*)ds.seen;	//(16 sectors here)
		fast = ds.fast;
		for (n = fast ? 2 : look && !(frametotal & 63); n > 0; n--)
		{
			i = ds.part;
			ds.part = (i + 1) & 15;
			sum = ds_changed(i);
			real = sum && i < 2 ? ds_rest(WORK, i) : 0;
			if (sum && (i > 1 || real != ds.rest[i]))
			{
				if (!fast)
				{
					ds.wait = ds.wait || ds.hold ? ds.wait : QUIET;		//all of it then
					continue;
				}
				ds.mark |= 1 << i;
				ds.moving |= sum != before[i];
				if (i < 2)
				{
					ds.rest[i] = real;
				}
			}
			if (fast)
			{
				before[i] = sum;
			}
		}
		if (fast && ds.part)
		{
			return;
		}
		if (ds.mark && (!ds.hold || (fast && ds.moving)))
		{
			if (!pokemon && !ds.failed && ds_soon(since))
			{
				ds.hold = 1;
			}
			else if ((ds_run(ds.mark, fast && ds.moving ? DS_SAVE : DS_GAME) & 7) == 1)
			{
				ds_written(now, since);
			}
		}
		if (fast)
		{
			ds.fast = ds.moving = 0;
		}
		return;
	}
#if DS_BACKGROUND
	if (!pokemon && ds.mark && !ds.hold)
	{
		if (!ds.back && dontstop)	//(main.c rommenu is not through with the saves yet when the game's first frames run)
		{
			ds_start(ds.failed || (!n && !ds_soon(since)) ? 0 : LATER, DS_GAME, n);	//(LATER: as below)
		}
		return;
	}
#endif
	if (ds.mark && !ds.hold)
	{
		real = pokemon || ds.failed || !n;	//(else the cart RAM is looked after below, and the list has time until something is saved)
		due = real ? ds_due(n) : 0;
		i = ds_run(due << base | (pokemon || (!n && !ds_soon(since)) || ds.failed ? 0 : LATER), DS_GAME) & 7;
		if (i == 1)
		{
			ds_written(now, since);
		}
		if (i == 4 && !n)
		{
			ds.hold = 1;
		}
		else
		{
			ds.mark = i == 4 ? 0 : ds.mark;
			ds_note(i == 1 ? 0xFF : due, n);
			return;
		}
	}
	if (!n || (!ds.fast && !look))
	{
		return;
	}
	fast = ds.fast;
	due = real = 0;
	do
	{
		i = ds.part;
		ds.here[i] = ds_look(i);
	} while (++ds.part < n && fast && pokemon);
#if DS_BACKGROUND
	if (ds.nokey)
#else
	if (ds.on == 2)
#endif
	{
		ds.moving = 0;
		memset(ds.news, 0, sizeof(ds.news));
	}
	if (!fast && ds.moving && !ds.wait)
	{
		ds.wait = QUIET;
		ds.found = 1;
	}
	if (ds.part < n)
	{
		return;
	}
	moved = ds.moving && (ds.found || (ds.still && !pokemon));
	ds.fast = ds.part = ds.moving = 0;
	if (!fast)
	{
#if DS_BACKGROUND
		if (!ds.wait && !ds.nokey && since >= SECONDS(30) && ds_bits(ds.late))
		{
			ds.wait = QUIET;	//work data only
			ds.found = 1;
		}
#endif
		return;
	}
	if (moved && (u16)(now - ds.newsat) < SECONDS(4))
	{
		ds.wait = QUIET;	//the game is not ready yet
		ds.found = 1;
		return;
	}
	if (pokemon)
	{
		for (i = 0; i < n; i++)
		{
			if (ds.here[i] != ds.done[i])
			{
				due |= 1 << i;
				real |= i > 1 || ds_rest(XGB_SRAM + i * SECTOR, i) != ds.rest[i];
			}
		}
		if (!real)
		{
			memset(ds.news, 0, sizeof(ds.news));
			return;
		}
	}
#if DS_BACKGROUND
	else
	{
		if (!ds_bits(ds.news) && (since < SECONDS(30) || !ds_bits(ds.late)))
		{
			return;
		}
		if (ds.back || ds_soon(since))
		{
			ds.wait = 30;
			ds.found = 1;
			return;
		}
		if (ds.hold & FAILED && (u16)(now - ds.busy) < SECONDS(30))
		{
			return;		//it is tried again anyway
		}
		for (i = 0; i < n; i++)
		{
			ds_look(i);	//(the first ones were looked at some frames ago)
		}
		if (ds.moving && (u16)(now - ds.newsat) < SECONDS(4))
		{
			ds.moving = 0;
			ds.wait = QUIET;
			ds.found = 1;
			return;
		}
		ds.torn = moved || ds.moving;
		ds.moving = 0;
		memset(ds.news, 0, sizeof(ds.news));
		memset(ds.late, 0, sizeof(ds.late));
		ds_start(((1 << n) - 1) << base, DS_SAVE, n);
		return;
	}
#else
	else if (!(i = ds_bits(ds.news)))
	{
		return;
	}
	else if (ds_soon(since) || ((ds.active >= WORKS || ds_bits(ds.with) > i)
		&& (u16)(now - ds.calm) < SECONDS(5) && (u16)(now - ds.newsat) < SECONDS(6)))
	{
		ds.wait = 60;
		ds.found = 1;
		return;
	}
#endif
	if (ds.hold & FAILED && !pokemon && (u16)(now - ds.busy) < SECONDS(30))
	{
		return;		//it is tried again anyway
	}
	if (!pokemon)		//(the first ones were looked at some frames ago: the file gets all of it as it is now)
	{
		for (i = 0; i < n; i++)
		{
			due |= (ds_look(i) != ds.done[i]) << i;
		}
		if (ds.moving && (u16)(now - ds.newsat) < SECONDS(4))
		{
			ds.moving = 0;
			ds.wait = QUIET;
			ds.found = 1;
			return;
		}
		ds.torn = moved || ds.moving;
		ds.moving = 0;
	}
	i = ds_run(due << base, DS_SAVE) & 7;
	if (i == 1)
	{
		ds_written(now, since);
	}
	ds_note(due, n);
	memset(ds.news, 0, sizeof(ds.news));
	memset(ds.late, 0, sizeof(ds.late));
}

#endif
