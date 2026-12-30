/* Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba). */
/* Headless Game Boy reference renderer on mGBA's own GB core. Line commands on stdin, each answered
 * with output then "ok" (same protocol as gbaharness).
 * usage: gbref ROM.gb MODEL [SAVE]   MODEL: DMG, SGB, CGB or AGB (screenshots are always the 160x144 GB screen);
 *                                    SAVE: battery save to load (a copy; the file is not written)
 *   frames N            run N GB frames
 *   frame               print the GB frame counter
 *   keys HEX            set GB keys (A=1 B=2 Sel=4 Start=8 R=10 L=20 U=40 D=80)
 *   shot PATH           write the 160x144 screen as PNG
 *   vram PATH           write both 8 KB VRAM banks to PATH
 *   peek ADDR N         print N bytes of GB memory from ADDR (current banks) in hex
 *   poke ADDR HEX       write one byte of GB memory (current banks)
 *   sram PATH           write the cartridge RAM to PATH
 *   huc3log N PATH      run N GB frames one instruction at a time, appending "frame ly pc mode value index"
 *                       to PATH whenever the HuC-3 mapper's state changes
 *   cgbpal              print the 64 CGB palette words (BG 0-31, OBJ 32-63) in hex
 *   iolog N PATH [LO HI]  run N GB frames one instruction at a time and append each write to a video register
 *                       (FF40-FF4F, FF51-FF55, FF68-FF6B), or to LO-HI (hex), to PATH as "frame ly pc reg value".
 *                       Seen: the loads to memory, push, inc/dec (hl) and the CB instructions on (hl)
 *   pclog N PATH LO HI  run N GB frames one instruction at a time and append "frame ly pc a sp time" for each
 *                       instruction executed at LO-HI (hex) to PATH
 *   idlescan N          run N GB frames one instruction at a time, noting the loops run and what they do (see the
 *                       comment above isClassify's structures: idle, counter and linear loops). Adds to what earlier
 *                       idlescan commands found; keys may change in between
 *   idlereport PATH     write what idlescan found so far to PATH: "total T isr I halt H frames N heads N ins N" (cycles,
 *                       of them in interrupt routines and in HALT; instructions run), then a line
 *                       per loop, most idle cycles first: bank:address of its head, end (its backward jump), vec (the
 *                       interrupt routine it runs in), entries, irqs taken in it, HALT cycles, ime (1 off, 2 on, 3 both
 *                       seen at entries), ie, depth (nesting), caller, per kind (work idle count linear) iterations
 *                       cycles instructions, ev (exits by ly timer if keys isr other none irq), exits
 *                       (ADDR:TIMES:FROM>TO:VECTOR:PC, the reads that changed when the loop was left; VECTOR:PC: the
 *                       interrupt routine and its instruction that wrote the cell, 00:0000 none), the loop's bytes, reads
 *                       (ADDR:VECTOR:PC, the first addresses read in its last idle or counter iteration), path
 *                       (BANK:PC:BYTES of the instructions that iteration ran, in order, calls included, each with
 *                       three bytes from its address as the CPU fetches them; "*P*N" after one: the P instructions
 *                       that end with it ran N more times right after, and stand once; "+": and more)
 *   idlereset           forget what idlescan found
 *   idleskip off|all|BANK:HEAD-END  from now on idlescan does not run the iterations of that loop (of every loop)
 *                       that would repeat the one before up to the core's next event: the time passes, a counter is
 *                       stepped. The machine must come out as without it (statehash): the test of whether a loop can be
 *                       skipped. idlereport's "skipped" counts the iterations left out
 *   ssave SLOT / sload SLOT  save / restore the whole machine (state, cartridge RAM and the cartridge clock's last
 *                       latch) in memory slot 0-63
 *   statehash           print a hash of the whole machine state (CPU, timing, memory, video, sound, cartridge RAM,
 *                       the cartridge clock's last latch)
 *   statedump PATH      write the serialized machine state to PATH
 *   rtc SECONDS         the cartridge clock starts at this time (Unix seconds) and runs with the GB's frames instead of
 *                       with the host's clock, and the
 *                       machine is reset (the mapper notes the time at power-on): two runs of a game with a clock are
 *                       then the same. Give it first
 *   mapper              print the mapper's number in mGBA (enum GBMemoryBankControllerType) and 1 if it has a read
 *                       handler before its ROM (Sachen, BBD, Hitek: the code that runs is not the ROM file's bytes), else 0.
 *                       (A ROM mGBA takes for a Sachen cartridge though it has the Nintendo logo in plain runs with its
 *                       header's mapper: see notSachen)
 *   audiolog PATH       write the sound registers' writes since the start to PATH (audiolog.h; apurender makes the sound)
 *   spin                loop without running the core (to try the watchdog)
 *   quit
 *
 * The watchdog: a command during which the machine gets no frame further in 30 s of this process's CPU time (the
 * environment's GBREF_WATCHDOG gives other seconds, 0 none) ends gbref with "error the core does not come back ...".
 * mGBA's core can loop for ever in its own event handling with a game it does not run right (Kou Dai Yao Guai - Bai
 * Jin Ban, a Sintax cartridge, in its sixth frame); a line and an end within the minute are better than a hang.
 */
#include <mgba/core/core.h>
#include <mgba/core/config.h>
#include <mgba/core/log.h>
#include <mgba/gb/core.h>
#include <mgba/internal/gb/gb.h>
#include <mgba/internal/gb/io.h>
#include <mgba/internal/sm83/sm83.h>
#include <mgba-util/vfs.h>
#include <fcntl.h>
#include <signal.h>
#include <sys/time.h>
#include <unistd.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pngwrite.h"
#include "audiolog.h"
#include <mgba/internal/gb/gb.h>
#include <mgba/internal/gb/video.h>
#include <mgba/internal/gb/renderers/software.h>

static int audioSkip(int reg) { (void) reg; return 0; }
/* bild: which video registers the game writes while a picture is drawn, line by line: bit 0 LCDC, 1 SCY, 2 SCX, 3 BGP, 4 OBP0, 5 OBP1, 6 WY, 7 WX, 8 VBK, 9 HDMA5, 10 BCPD, 11 OCPD, 12 DMA, 13 STAT, 14 LYC */
static uint16_t bildSchreibt[154]; static int bildAn;
void __real_GBIOWrite(struct GB* gb, unsigned address, uint8_t value);
static void fensterZeile(struct GB* gb, unsigned address);
void __wrap_GBIOWrite(struct GB* gb, unsigned address, uint8_t value) {
	if (address >= 0x30 && address < 0x40) {
		audioNote(mTimingGlobalTime(gb->audio.timing) * 2, address, value);
	}
	if (bildAn && address >= 0x40 && address < 0x80 && gb->video.ly < 154) {
		static const int8_t bit[64] = { 1, 14, 2, 3, 0, 15, 13, 4, 5, 6, 7, 8, 0, 0, 0, 9, 0, 0, 0, 0, 0, 10, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 11, 0, 12 };
		int b = bit[address - 0x40]; if (b) bildSchreibt[gb->video.ly] |= 1 << (b - 1);
	}
	fensterZeile(gb, address); __real_GBIOWrite(gb, address, value);
}

static void quietLog(struct mLogger* logger, int category, enum mLogLevel level, const char* format, va_list args) {
	(void) logger;
	(void) category;
	(void) level;
	(void) format;
	(void) args;
}
static struct mLogger logger = { .log = quietLog };

#define W 160
#define H 144
#include "zeilenhash.h"
#include "bildspeicher.h"
static color_t video[256 * 224];
static void (*malZeile)(struct GBVideoRenderer*, int, int, int);
static struct Fenster fenster;
static void fensterZeile(struct GB* gb, unsigned address) {	/* before LCDC or WY is written: has a line begun with the values so far that is WY's, or behind WY's, with the window on? (bildspeicher.h) */
	static int zuletzt; int ly = gb->video.ly, wy = gb->memory.io[0x4A]; if (address != 0x40 && address != 0x4A) return;
	if ((gb->memory.io[0x40] & 0xA0) == 0xA0 && wy < 144 && !fenster.vor && (ly > zuletzt ? wy >= zuletzt && wy <= ly : ly < zuletzt && wy <= ly)) fenster.vor = wy + 1;
	zuletzt = ly;
}
static void malAlle(struct GBVideoRenderer* r, int von, int bis, int y) { struct GBVideoSoftwareRenderer* q = (struct GBVideoSoftwareRenderer*) r; MALE(malZeile, q, &fenster, von, bis, y); }
static void malGrau(struct GBVideoRenderer* r, int von, int bis, int y) {	/* a grey game: the sprites in a grey Game Boy's order (figurenVorrang) */
	if (von) { malAlle(r, von, bis, y); return; }
	static union GBOAM reihe; union GBOAM* alt = r->oam; figurenVorrang((uint8_t*) &reihe, (const uint8_t*) alt, y, ((struct GBVideoSoftwareRenderer*) r)->lcdc & 4 ? 16 : 8); r->oam = &reihe; malAlle(r, von, bis, y); r->oam = alt;
}

/* one instruction, as core->step runs it: a HALT sleeps within its own step, to the instruction or the interrupt
 * that follows the wake. But core->step does not come back from a HALT that nothing ends (no interrupt source
 * enabled, or one that never asks: Super Sonik II halts with IE = $80): SM83Tick asks the core for its events as
 * long as the CPU is due for them, and a sleeping CPU always is. Here the events of a sleeping CPU are asked for one
 * call at a time, and at the end of a frame the step comes back with the CPU still asleep; the next one sleeps on */
static void step1(struct mCore* core) {
	struct SM83Core* cpu = core->cpu;
	for (;;) {
		while (cpu->halted && cpu->cycles >= cpu->nextEvent) {
			uint32_t frame = core->frameCounter(core);
			cpu->irqh.processEvents(cpu);
			if (cpu->halted && core->frameCounter(core) != frame) {
				return;
			}
		}
		SM83Tick(cpu);
		if (cpu->executionState == SM83_CORE_FETCH) {
			return;
		}
	}
}

/* a byte of code as the CPU fetches it. Some mappers (Sachen, BBD, Hitek) have a read handler before their ROM that
 * moves addresses or swaps data bits, and rawRead8 does not go through it: what it gives there is not what runs.
 * The handler's own state (Sachen counts its reads) is put back */
static uint8_t code8(struct mCore* core, uint16_t a) {
	struct GBMemory* m = &((struct GB*) core->board)->memory;
	if (m->mbcRead && a < 0x8000 && a < m->romSize && (a < 0x4000 ? m->mbcReadBank0 : m->mbcReadBank1)) {
		union GBMBCState st = m->mbcState;
		uint8_t v = m->mbcRead(m, a);
		m->mbcState = st;
		return v;
	}
	return core->rawRead8(core, a, -1);
}

/* address a video register write by the instruction at PC goes to, or -1 */
static int ioTarget(struct mCore* core, struct SM83Core* cpu, uint8_t* value, unsigned lo, unsigned hi) {
	uint8_t op = code8(core, cpu->pc);
	int addr = -1;
	*value = cpu->a;
	if (op == 0xE0) {
		addr = 0xFF00 | code8(core, cpu->pc + 1);
	} else if (op == 0xE2) {
		addr = 0xFF00 | cpu->c;
	} else if (op == 0xEA) {
		addr = code8(core, cpu->pc + 1) | code8(core, cpu->pc + 2) << 8;
	} else if (op == 0x02) {
		addr = cpu->bc;
	} else if (op == 0x12) {
		addr = cpu->de;
	} else if (op == 0x22 || op == 0x32 || op == 0x77) {
		addr = cpu->hl;
	} else if (op == 0x36) {
		addr = cpu->hl;
		*value = code8(core, cpu->pc + 1);
	} else if ((op & 0xCF) == 0xC5) {
		const uint8_t r[] = { cpu->b, cpu->d, cpu->h, cpu->a };
		addr = (cpu->sp - 1) & 0xFFFF;	/* the high byte; the low byte goes below it */
		*value = r[(op >> 4) & 3];
	} else if (op >= 0x70 && op <= 0x75) {
		const uint8_t r[] = { cpu->b, cpu->c, cpu->d, cpu->e, cpu->h, cpu->l };
		addr = cpu->hl;
		*value = r[op - 0x70];
	} else if (op == 0x34 || op == 0x35) {	/* inc/dec (hl) */
		addr = cpu->hl;
		*value = core->rawRead8(core, addr, -1) + (op == 0x34 ? 1 : -1);
	} else if (op == 0xCB) {		/* rotates, shifts, res and set on (hl); bit writes nothing */
		uint8_t cb = code8(core, cpu->pc + 1);
		if ((cb & 7) == 6 && (cb & 0xC0) != 0x40) {
			addr = cpu->hl;
			uint8_t m = core->rawRead8(core, addr, -1);
			int bit = 1 << ((cb >> 3) & 7);
			int carry = cpu->f.c;
			switch (cb >> 3) {
			case 0: m = m << 1 | m >> 7; break;			/* rlc */
			case 1: m = m >> 1 | m << 7; break;			/* rrc */
			case 2: m = m << 1 | carry; break;			/* rl */
			case 3: m = m >> 1 | carry << 7; break;			/* rr */
			case 4: m = m << 1; break;				/* sla */
			case 5: m = m >> 1 | (m & 0x80); break;			/* sra */
			case 6: m = m << 4 | m >> 4; break;			/* swap */
			case 7: m = m >> 1; break;				/* srl */
			default: m = cb & 0x40 ? m | bit : m & ~bit; break;	/* set, res */
			}
			*value = m;
		}
	}
	if (hi) {
		return addr >= (int) lo && addr <= (int) hi ? addr : -1;
	}
	if ((addr >= 0xFF40 && addr <= 0xFF4F) || (addr >= 0xFF51 && addr <= 0xFF55) || (addr >= 0xFF68 && addr <= 0xFF6B)) {
		return addr;
	}
	return -1;
}

/* idlescan. A loop is a backward JR/JP and its target, the head: the code from the head to that jump. (Two backward
 * jumps to one head are two loops, the shorter inside the longer.) Loops nest (a stack of active loops), and the code of each interrupt routine has its own loops: a loop does
 * not see what interrupt routines taken meanwhile read and write, nor their time. An iteration runs from one arrival
 * at the head by a backward jump to the next. Compared with the iteration before it is
 *   idle     the registers at the head are the same (A and F may differ if it reads a clock), nothing was written
 *            (or memory was left as it was, and not to a register that acts on any write: DIV, SC, DMA, HDMA5, a
 *            cartridge clock's latch) and every address read gave the value it gave then, the clocks excepted (P1,
 *            the serial port, DIV, TIMA, IF, NR52, STAT, LY, HDMA5, IE);
 *   counter  as idle, but one of BC, DE, HL, SP stepped (A may follow it), or A alone, or one written cell, by the same
 *            amount as the time before;
 *   linear   BC, DE, HL and SP stepped as the time before, and every read and write is at the address of the time
 *            before plus the same step as then (a copy, a fill, a sum: A and the data may differ);
 *   work     anything else.
 * The cycles and instructions of idle, counter and linear iterations are credited once: an outer loop's iteration is
 * credited without what its inner loops were credited meanwhile. A loop is left when it runs outside its code with
 * the stack not below where it was entered, when an outer loop's head is reached, or when its interrupt routine
 * returns. The reads whose value changed in its last iteration name what it waited for; if none did and an interrupt
 * was taken in it, the interrupt's routine took it out of the loop. */
#define IS_MAXACC 48
#define IS_DEPTH 8
#define IS_CTX 9
#define IS_PATH 40
#define IS_FOLD 16			/* the longest part of a way that is folded when it repeats */
struct isAcc { uint16_t addr; uint8_t val; uint8_t old; };
struct isIter {
	uint16_t r[5];			/* af bc de hl sp */
	int nreads, nwrites, overflow;
	struct isAcc reads[IS_MAXACC], writes[IS_MAXACC];
};
enum { IS_WORK, IS_IDLE, IS_COUNT, IS_LINEAR, IS_KINDS };
struct isHead {
	uint64_t key;			/* bank << 32 | head << 16 | end, all ones: empty */
	uint16_t end;			/* its backward jump */
	uint16_t vec;			/* interrupt routine it runs in (its vector), 0: none */
	uint64_t n[IS_KINDS], cyc[IS_KINDS], ins[IS_KINDS];	/* iterations, credited cycles and instructions by kind */
	uint64_t haltCyc;		/* HALT inside its iterations */
	uint64_t entries, irqs;		/* times entered; interrupts taken while it was the innermost loop */
	uint32_t ev[8];			/* exits: ly timer if keys isr other none irq */
	uint16_t caller;		/* the return address on the stack at the last entry (0: none there) */
	uint8_t ime, ie, depth;		/* IME seen at entries (bit 0: off, bit 1: on), IE at the last, deepest nesting */
	struct { uint16_t addr; uint8_t from, to; uint32_t n; } exits[4];	/* reads that changed when it was left */
	int16_t delta[5];		/* counter: the step of A, bc, de, hl, [4] of the cell or sp; linear: of bc de hl sp */
	uint8_t deltaKind;
	uint16_t cell;			/* counter: the cell that steps (0: a register does) */
	uint16_t exitVal[2];		/* counter: the register's value at the head when the loop was left, the last two times */
	uint32_t nExit;
	uint64_t skipped;		/* idleskip: iterations not run */
	uint16_t rd8[8];		/* the first addresses read in the last idle or counter iteration */
	uint8_t nrd8;
	uint32_t path[IS_PATH];		/* the instructions it ran, in order (bank << 16 | pc), and whether there were more */
	uint8_t pathOp[IS_PATH][3];	/* and their bytes, as the machine had them mapped */
	uint8_t pathPer[IS_PATH];	/* n: the n instructions that end here were run again right after ... */
	uint16_t pathRep[IS_PATH];	/* ... this many more times (a loop inside the loop: kept once) */
	uint8_t* code;			/* its bytes from the head to the end of its jump, as mapped when it was first run */
	uint16_t codeLen;
	uint8_t npath, pathMore;
	int16_t rd[IS_MAXACC], wd[IS_MAXACC];
};
struct isAct {				/* a loop being run */
	struct isHead* hd;
	int ctx;			/* 0: the program, n: the n-th nested interrupt routine */
	int havePrev;
	int irq;			/* an interrupt was taken in this iteration */
	uint32_t path[IS_PATH];		/* the instructions of this iteration so far */
	uint8_t pathOp[IS_PATH][3];
	uint8_t pathPer[IS_PATH];
	uint16_t pathRep[IS_PATH];
	uint32_t foldAt;		/* where the way's last jump back went, and where that instruction stands in it */
	uint8_t foldIdx;
	uint8_t npath, pathMore;
	uint32_t master;		/* the core's event clock at the start of the iteration: it moves when an event is run */
	uint16_t entrySp;
	uint64_t t, deeper, halt, credCyc, ins, credIns;	/* at the start of the iteration */
	struct isIter prev, cur;
};
#define IS_HASH 65536
static struct isHead* isTab;
static struct isAct isStack[IS_DEPTH];
static int isDepth;
static int isCtx;			/* depth of interrupt routines */
static uint16_t isCtxSp[IS_CTX], isCtxVec[IS_CTX];
static uint64_t isDeeper[IS_CTX];	/* time spent in contexts above this one */
static uint64_t isCredCyc[IS_CTX], isCredIns[IS_CTX], isIns[IS_CTX];
static uint64_t isHaltCtx[IS_CTX];	/* HALT time by the context that halted */
static uint64_t isTotal, isIsrT, isHaltT, isFrames, isInsAll;
static uint8_t* isIsrWrote;		/* per address: an interrupt routine wrote it */
static uint32_t* isWriter;		/* its vector << 16 | the PC of the write */
static uint16_t isPc, isLastPc, isLastSp;
static int isSkip;			/* idleskip: 0 off, 1 the loop isSkipKey, 2 every loop */
static uint64_t isSkipKey, isSkipIters, isSkipChunks;
static int isStarted;
static struct mCore* isCore;
static void (*isStore8)(struct SM83Core*, uint16_t, int8_t);
static uint8_t (*isLoad8)(struct SM83Core*, uint16_t);

static int isClock(uint16_t a) {
	return a == 0xFF00 || a == 0xFF01 || a == 0xFF02 || a == 0xFF04 || a == 0xFF05 || a == 0xFF0F || a == 0xFF26 || a == 0xFF41 ||
	       a == 0xFF44 || a == 0xFF55 || a == 0xFFFF;
}
static uint8_t isLoadHook(struct SM83Core* cpu, uint16_t a) {
	uint8_t v = isLoad8(cpu, a);
	for (int d = isDepth - 1; d >= 0 && isStack[d].ctx == isCtx; --d) {
		struct isIter* it = &isStack[d].cur;
		int i;
		if (it->overflow) {
			continue;
		}
		for (i = 0; i < it->nreads && it->reads[i].addr != a; ++i);
		if (i < it->nreads) {
			continue;
		}
		if (i < IS_MAXACC) {
			it->reads[i].addr = a;
			it->reads[i].val = v;
			++it->nreads;
		} else {
			it->overflow = 1;
		}
	}
	return v;
}
static void isStoreHook(struct SM83Core* cpu, uint16_t a, int8_t v) {
	if (isCtx) {
		isIsrWrote[a] = 1;
		isWriter[a] = (uint32_t) isCtxVec[isCtx] << 16 | isPc;
	}
	uint8_t old = isCore->rawRead8(isCore, a, -1);
	isStore8(cpu, a, v);
	/* what the write left there. Memory (VRAM, cartridge RAM, WRAM, OAM, HRAM) is read back: a write the hardware
	 * did not take (VRAM while the LCD draws, cartridge RAM that is off) has changed nothing. Hardware registers and
	 * the mapper's ($0000-$7FFF) do not read back what they were given: there the value written counts */
	uint8_t now = (a >= 0x8000 && a < 0xFF00) || (a >= 0xFF80 && a != 0xFFFF) ? isCore->rawRead8(isCore, a, -1) : (uint8_t) v;
	for (int d = isDepth - 1; d >= 0 && isStack[d].ctx == isCtx; --d) {
		struct isIter* it = &isStack[d].cur;
		int i;
		if (it->overflow) {
			continue;
		}
		for (i = 0; i < it->nwrites && it->writes[i].addr != a; ++i);
		if (i == it->nwrites) {
			if (i == IS_MAXACC) {
				it->overflow = 1;
				continue;
			}
			it->writes[i].addr = a;
			it->writes[i].old = old;
			++it->nwrites;
		}
		it->writes[i].val = now;
	}
}
static struct isHead* isFind(uint64_t key) {
	uint32_t h = (uint32_t) ((key ^ key >> 29) * 2654435761u) >> 16;
	for (;;) {
		struct isHead* e = &isTab[h & (IS_HASH - 1)];
		if (e->key == key) {
			return e;
		}
		if (e->key == ~0ULL) {
			memset(e, 0, sizeof(*e));
			e->key = key;
			e->end = key & 0xFFFF;
			return e;
		}
		++h;
	}
}
static int isReadVal(const struct isIter* it, uint16_t a, uint8_t* v) {
	for (int i = 0; i < it->nreads; ++i) {
		if (it->reads[i].addr == a) {
			*v = it->reads[i].val;
			return 1;
		}
	}
	return 0;
}
static int isOwnWrite(const struct isIter* it, uint16_t a) {
	for (int j = 0; j < it->nwrites; ++j) {
		if (it->writes[j].addr == a) {
			return 1;
		}
	}
	return 0;
}
/* what changed: index into ev for the first kind of read of `it` whose value differs from `prev` */
static int isEvent(const struct isIter* prev, const struct isIter* it) {
	int best = 6;
	for (int i = 0; i < it->nreads; ++i) {
		uint8_t v;
		uint16_t a = it->reads[i].addr;
		if (!isReadVal(prev, a, &v) || v == it->reads[i].val || isOwnWrite(it, a)) {
			continue;
		}
		int e = a == 0xFF41 || a == 0xFF44 || a == 0xFF55 ? 0 : a == 0xFF04 || a == 0xFF05 ? 1 : a == 0xFF0F || a == 0xFFFF ? 2 :
		        a == 0xFF00 ? 3 : isIsrWrote[a] ? 4 : 5;
		if (e < best) {
			best = e;
		}
	}
	return best;
}
/* a write that does something whatever the value: DIV (reset), SC (starts a transfer), DMA, HDMA5 (start a copy),
 * $6000-$7FFF (latches a cartridge clock) */
static int isActionWrite(uint16_t a) {
	return a == 0xFF04 || a == 0xFF02 || a == 0xFF46 || a == 0xFF55 || (a >= 0x6000 && a < 0x8000);
}
static int isClassify(struct isHead* hd, const struct isIter* p, const struct isIter* it) {
	if (it->overflow || p->overflow) {
		hd->deltaKind = 0;
		return IS_WORK;
	}
	for (int j = 0; j < it->nwrites; ++j) {
		if (isActionWrite(it->writes[j].addr)) {
			hd->deltaKind = 0;
			return IS_WORK;
		}
	}
	/* idle or counter: the same reads */
	int same = 1, clock = 0;
	for (int i = 0; i < it->nreads && same; ++i) {
		uint8_t v;
		uint16_t a = it->reads[i].addr;
		clock |= isClock(a);
		if (!isClock(a) && (!isReadVal(p, a, &v) || v != it->reads[i].val) && !isOwnWrite(it, a)) {
			same = 0;	/* (a counter cell it writes itself is read back changed) */
		}
	}
	int16_t d[5] = { 0 };
	int nd = 0, effWrites = 0;
	for (int i = 1; i < 5; ++i) {
		d[i] = it->r[i] - p->r[i];
		nd += d[i] != 0;
	}
	if (same) {
		int da = (it->r[0] >> 8) - (p->r[0] >> 8);
		int16_t cell = 0;
		uint16_t cellAddr = 0;
		for (int j = 0; j < it->nwrites; ++j) {
			if (it->writes[j].val != it->writes[j].old) {
				++effWrites;
				cell = (int16_t) (it->writes[j].val - it->writes[j].old);
				cellAddr = it->writes[j].addr;
			}
		}
		/* (A and the flags may differ where the loop reads a clock: "ldh a,[STAT]; and 3; cp 3; jr nz" arrives at
		 * its head with the mode it last read. Without a clock tick in between it would not differ) */
		if (!nd && !effWrites && (it->r[0] == p->r[0] || clock)) {
			hd->deltaKind = 0;
			return IS_IDLE;
		}
		/* one pair steps (A may follow it: dec bc, ld a,b, or c), or A alone, or one cell (A may hold it); with
		 * writes, to the cells of the time before (a fill that writes what is there already moves on: linear) */
		int moved = it->nwrites != p->nwrites;
		for (int j = 0; j < it->nwrites && !moved; ++j) {
			moved = it->writes[j].addr != p->writes[j].addr;
		}
		if (!moved && ((nd == 1 && !effWrites) || (!nd && !effWrites && da) || (!nd && effWrites == 1))) {
			int16_t c[5] = { nd || effWrites ? 0 : da, d[1], d[2], d[3], effWrites ? cell : d[4] };
			int again = hd->deltaKind == IS_COUNT && !memcmp(c, hd->delta, sizeof(c));
			memcpy(hd->delta, c, sizeof(c));
			hd->deltaKind = IS_COUNT;
			hd->cell = effWrites ? cellAddr : 0;
			return again ? IS_COUNT : IS_WORK;
		}
	}
	/* linear: the registers step as before, reads and writes move by the same steps as before */
	if (!nd || it->nreads != p->nreads || it->nwrites != p->nwrites) {
		hd->deltaKind = 0;
		return IS_WORK;
	}
	int16_t rd[IS_MAXACC], wd[IS_MAXACC];
	int moved = 0;
	for (int i = 0; i < it->nreads; ++i) {
		rd[i] = it->reads[i].addr - p->reads[i].addr;
		moved |= rd[i] != 0;
		if (!rd[i] && it->reads[i].val != p->reads[i].val && !isClock(it->reads[i].addr) && !isOwnWrite(it, it->reads[i].addr)) {
			hd->deltaKind = 0;
			return IS_WORK;
		}
	}
	for (int i = 0; i < it->nwrites; ++i) {
		wd[i] = it->writes[i].addr - p->writes[i].addr;
		moved |= wd[i] != 0;
	}
	if (!moved) {
		hd->deltaKind = 0;
		return IS_WORK;
	}
	int again = hd->deltaKind == IS_LINEAR && !memcmp(d + 1, hd->delta + 1, sizeof(int16_t) * 4) &&
	            !memcmp(rd, hd->rd, sizeof(int16_t) * it->nreads) && !memcmp(wd, hd->wd, sizeof(int16_t) * it->nwrites);
	memcpy(hd->delta, d, sizeof(d));
	memcpy(hd->rd, rd, sizeof(int16_t) * it->nreads);
	memcpy(hd->wd, wd, sizeof(int16_t) * it->nwrites);
	hd->deltaKind = IS_LINEAR;
	return again ? IS_LINEAR : IS_WORK;
}
/* the register a counter loop steps: 0 A, 1-3 bc de hl; -1: a cell, sp or none */
static int isCountReg(const struct isHead* hd) {
	if (hd->deltaKind != IS_COUNT || hd->cell || hd->delta[4]) {
		return -1;
	}
	for (int i = 0; i < 4; ++i) {
		if (hd->delta[i]) {
			return i;
		}
	}
	return -1;
}
static int isBackJump(uint8_t op) {
	return op == 0x18 || op == 0x20 || op == 0x28 || op == 0x30 || op == 0x38 || op == 0xC3 || op == 0xC2 || op == 0xCA ||
	       op == 0xD2 || op == 0xDA || op == 0xE9;
}
static void isSnap(struct SM83Core* cpu, struct isIter* it) {
	it->r[0] = cpu->a << 8 | cpu->f.packed;
	it->r[1] = cpu->bc;
	it->r[2] = cpu->de;
	it->r[3] = cpu->hl;
	it->r[4] = cpu->sp;
	it->nreads = it->nwrites = it->overflow = 0;
}
/* the innermost loop is left: what it waited for, and the reads that changed */
static void isLeave(void) {
	struct isAct* a = &isStack[--isDepth];
	struct isHead* hd = a->hd;
	const struct isIter* it = &a->cur;
	int cr = isCountReg(hd);
	if (cr >= 0 && a->havePrev) {
		hd->exitVal[1] = hd->exitVal[0];
		hd->exitVal[0] = cr ? it->r[cr] : it->r[0] >> 8;
		++hd->nExit;
	}
	if (!a->havePrev || !(hd->n[IS_IDLE] || hd->n[IS_COUNT])) {
		return;
	}
	int e = isEvent(&a->prev, it);
	int changed = 0;
	for (int i = 0; i < it->nreads; ++i) {
		uint8_t v;
		uint16_t ad = it->reads[i].addr;
		if (!isReadVal(&a->prev, ad, &v) || v == it->reads[i].val) {
			continue;
		}
		changed = 1;
		int j, least = 0;
		for (j = 0; j < 4 && !(hd->exits[j].n && hd->exits[j].addr == ad); ++j) {
			if (hd->exits[j].n < hd->exits[least].n) {
				least = j;
			}
		}
		if (j == 4) {
			j = least;
			if (hd->exits[j].n > 1) {
				continue;
			}
			hd->exits[j].n = 0;
			hd->exits[j].addr = ad;
		}
		++hd->exits[j].n;
		hd->exits[j].from = v;
		hd->exits[j].to = it->reads[i].val;
	}
	/* no read changed at all (a cell the loop writes itself included), but an interrupt was taken and the loop did
	 * not go on after it: its routine left the loop (jr to itself with the interrupts on, waiting to be taken out) */
	++hd->ev[e == 6 && a->irq && !changed ? 7 : e];
}
static void isStartIter(struct isAct* a, struct SM83Core* cpu) {
	a->t = isTotal;
	a->deeper = isDeeper[a->ctx];
	a->halt = isHaltCtx[a->ctx];
	a->credCyc = isCredCyc[a->ctx];
	a->ins = isIns[a->ctx];
	a->credIns = isCredIns[a->ctx];
	a->irq = 0;
	a->npath = a->pathMore = 0;
	a->foldAt = ~0u;
	a->master = ((struct GB*) isCore->board)->timing.masterCycles;
	isSnap(cpu, &a->cur);
}
/* the way's last instructions repeat the ones before them (a loop inside the loop went round again): they are
 * taken out and counted at the end of the part that stays. So the way of a loop does not end in its inner loop */
static int isFoldP(struct isAct* a, int p) {
	int n = a->npath;
	if (p < 1 || p > IS_FOLD || 2 * p > n) {
		return 0;
	}
	uint8_t lp = a->pathPer[n - p - 1];
	if (a->path[n - 1] != a->path[n - p - 1] || a->pathPer[n - 1] || (lp && lp != p)) {
		return 0;
	}
	for (int j = 0; j < p; ++j) {
		if (a->path[n - 2 * p + j] != a->path[n - p + j] ||
		    (j != p - 1 && (a->pathPer[n - 2 * p + j] != a->pathPer[n - p + j] ||
		                    a->pathRep[n - 2 * p + j] != a->pathRep[n - p + j]))) {
			return 0;
		}
	}
	a->npath = n - p;
	a->pathPer[n - p - 1] = p;
	if (a->pathRep[n - p - 1] < 0xFFFF) {
		++a->pathRep[n - p - 1];
	}
	return 1;
}
static int isFold(struct isAct* a) {
	for (int p = 1; p <= IS_FOLD && 2 * p <= a->npath; ++p) {
		if (isFoldP(a, p)) {
			return 1;
		}
	}
	return 0;
}
static void isReset(void) {
	if (!isTab) {
		isTab = malloc(sizeof(*isTab) * IS_HASH);
		memset(isTab, 0xFF, sizeof(*isTab) * IS_HASH);
		isIsrWrote = calloc(65536, 1);
		isWriter = calloc(65536, sizeof(*isWriter));
	}
	for (int i = 0; i < IS_HASH; ++i) {
		if (isTab[i].key != ~0ULL) {
			free(isTab[i].code);
		}
	}
	memset(isTab, 0xFF, sizeof(*isTab) * IS_HASH);
	memset(isIsrWrote, 0, 65536);
	isDepth = isCtx = isStarted = 0;
	isTotal = isIsrT = isHaltT = isFrames = isInsAll = 0;
	isSkipIters = isSkipChunks = 0;
	memset(isDeeper, 0, sizeof(isDeeper));
	memset(isCredCyc, 0, sizeof(isCredCyc));
	memset(isCredIns, 0, sizeof(isCredIns));
	memset(isIns, 0, sizeof(isIns));
	memset(isHaltCtx, 0, sizeof(isHaltCtx));
}
static void idleScan(struct mCore* core, uint32_t frames) {
	struct GB* gb = core->board;
	struct SM83Core* cpu = core->cpu;
	isCore = core;
	if (!isTab) {
		isReset();
	}
	isLoad8 = cpu->memory.load8;
	isStore8 = cpu->memory.store8;
	cpu->memory.load8 = isLoadHook;
	cpu->memory.store8 = isStoreHook;
	uint32_t end = core->frameCounter(core) + frames;
	uint16_t pc = cpu->pc, sp = cpu->sp;
	uint8_t op = code8(core, pc);
	if (isStarted && (pc != isLastPc || sp != isLastSp)) {
		/* the machine ran without the scan in between: the loops being run are forgotten */
		isDepth = isCtx = 0;
	}
	isStarted = 1;
	uint64_t t = mTimingGlobalTime(&gb->timing);
	isFrames += frames;
	while (core->frameCounter(core) < end) {
		isPc = pc;
		unsigned noted = 0;	/* the loops (by depth) whose way took this instruction */
		if (!cpu->halted) {
			/* the instruction about to run, for the loops of this context: the way an iteration takes */
			uint32_t at = (pc >= 0x4000 && pc < 0x8000 ? (uint32_t) gb->memory.currentBank << 16 : 0) | pc;
			int have = 0;
			uint8_t b1 = 0, b2 = 0;
			for (int d = isDepth - 1; d >= 0 && isStack[d].ctx == isCtx; --d) {
				struct isAct* a = &isStack[d];
				if (a->npath && at <= a->path[a->npath - 1]) {
					/* a jump back. To where the last one went: what ran since is that part again, if it is
					 * the same (only this is looked at: it is done for every instruction. A part with a loop
					 * of its own inside, and the last time round, which ends without a jump back, are left
					 * to the end of the iteration and to idlescan.py) */
					if (a->foldAt == at && a->foldIdx < a->npath) {
						isFoldP(a, a->npath - a->foldIdx);
					}
					a->foldAt = at;
					a->foldIdx = a->npath;
				}
				if (a->npath < IS_PATH) {
					if (!have) {
						/* (its bytes from the machine: a multicart maps its ROM as it likes, and code runs in RAM) */
						b1 = code8(core, (uint16_t) (pc + 1));
						b2 = code8(core, (uint16_t) (pc + 2));
						have = 1;
					}
					a->pathOp[a->npath][0] = op;
					a->pathOp[a->npath][1] = b1;
					a->pathOp[a->npath][2] = b2;
					a->pathPer[a->npath] = 0;
					a->pathRep[a->npath] = 0;
					a->path[a->npath++] = at;
					noted |= 1u << d;
				} else {
					a->pathMore = 1;
				}
			}
		}
		int wasHalted = cpu->halted || op == 0x76;	/* (a HALT may sleep within its own step) */
		step1(core);
		uint64_t nt = mTimingGlobalTime(&gb->timing);
		uint64_t dt = nt - t;
		t = nt;
		isTotal += dt;
		if (wasHalted) {
			isHaltT += dt;
			isHaltCtx[isCtx] += dt;
		} else {
			++isIns[isCtx];
			++isInsAll;
		}
		if (isCtx) {
			isIsrT += dt;
		}
		for (int d = 0; d < isCtx; ++d) {
			isDeeper[d] += dt;
		}
		uint16_t npc = cpu->pc, nsp = cpu->sp;
		/* an interrupt was taken: at a vector, 2 bytes pushed, not by call or rst. The core takes it in place of the
		 * instruction it was about to run, and pushes that one's address: so it is told from a call when that
		 * instruction is one (a HALT followed by a call: every interrupt it wakes for) */
		int isCall = (op & 0xC7) == 0xC4 || op == 0xCD || (op & 0xC7) == 0xC7;
		int atVector = npc >= 0x40 && npc <= 0x60 && !(npc & 7) && nsp == (uint16_t) (sp - 2);
		int inPlace = atVector &&
		              (core->rawRead8(core, nsp, -1) | core->rawRead8(core, (uint16_t) (nsp + 1), -1) << 8) == pc;
		if (atVector && (!isCall || inPlace) && isCtx < IS_CTX - 1) {
			if (inPlace) {
				/* the core took the interrupt in place of the instruction: it runs after the routine, and is
				 * noted then */
				for (int d = 0; d < isDepth; ++d) {
					if (noted & 1u << d) {
						--isStack[d].npath;
					}
				}
				if (!wasHalted) {
					--isIns[isCtx];
					--isInsAll;
				}
			}
			if (isDepth && isStack[isDepth - 1].ctx == isCtx) {
				++isStack[isDepth - 1].hd->irqs;
				isStack[isDepth - 1].irq = 1;
			}
			++isCtx;
			isCtxSp[isCtx] = sp;
			isCtxVec[isCtx] = npc;
			isDeeper[isCtx] = 0;
			isCredCyc[isCtx] = isCredIns[isCtx] = isIns[isCtx] = isHaltCtx[isCtx] = 0;
		} else if (isCtx && (uint16_t) (nsp - isCtxSp[isCtx]) < 0x100 &&
		           (nsp != isCtxSp[isCtx] || op == 0xC9 || op == 0xD9 || (op & 0xE7) == 0xC0)) {
			/* its return (or the stack is above its entry: the routine dropped its frame) */
			while (isDepth && isStack[isDepth - 1].ctx == isCtx) {
				isLeave();
			}
			--isCtx;
		} else {
			/* left: outside its code, the stack not below its entry */
			while (isDepth && isStack[isDepth - 1].ctx == isCtx) {
				struct isAct* a = &isStack[isDepth - 1];
				uint16_t lo = a->hd->key >> 16 & 0xFFFF;
				if ((npc < lo || npc > a->hd->end) && (int16_t) (nsp - a->entrySp) >= 0) {
					isLeave();
				} else {
					break;
				}
			}
			if (isBackJump(op) && npc <= pc && !wasHalted) {
				uint64_t key = (npc >= 0x4000 && npc < 0x8000 ? (uint64_t) gb->memory.currentBank << 32 : 0) |
				               (uint32_t) npc << 16 | pc;
				int k;
				for (k = isDepth - 1; k >= 0 && isStack[k].ctx == isCtx && isStack[k].hd->key != key; --k);
				if (k >= 0 && isStack[k].ctx == isCtx) {
					while (isDepth - 1 > k) {
						isLeave();
					}
					struct isAct* a = &isStack[k];
					struct isHead* hd = a->hd;
					int c = a->havePrev ? isClassify(hd, &a->prev, &a->cur) : IS_WORK;
					/* (the HALT time of its own context: that of an interrupt routine is in isDeeper already. Taken
					 * from the global count, a loop whose iteration spanned a routine that halted came out below 0) */
					uint64_t hcyc = isHaltCtx[a->ctx] - a->halt;
					uint64_t away = isDeeper[a->ctx] - a->deeper + hcyc;
					uint64_t cyc = isTotal - a->t > away ? isTotal - a->t - away : 0;
					uint64_t ins = isIns[a->ctx] - a->ins;
					++hd->n[c];
					hd->haltCyc += hcyc;
					if (c != IS_WORK) {
						uint64_t inner = isCredCyc[a->ctx] - a->credCyc, innerIns = isCredIns[a->ctx] - a->credIns;
						cyc = cyc > inner ? cyc - inner : 0;
						ins = ins > innerIns ? ins - innerIns : 0;
						isCredCyc[a->ctx] += cyc;
						isCredIns[a->ctx] += ins;
					}
					hd->cyc[c] += cyc;
					hd->ins[c] += ins;
					if (c == IS_IDLE || c == IS_COUNT) {
						while (isFold(a)) {
						}
						memcpy(hd->path, a->path, sizeof(uint32_t) * a->npath);
						memcpy(hd->pathOp, a->pathOp, 3 * a->npath);
						memcpy(hd->pathPer, a->pathPer, a->npath);
						memcpy(hd->pathRep, a->pathRep, sizeof(uint16_t) * a->npath);
						hd->npath = a->npath;
						hd->pathMore = a->pathMore;
						hd->nrd8 = 0;
						for (int q = 0; q < a->cur.nreads && hd->nrd8 < 8; ++q) {
							/* (not what it pops: the stack just above where the loop was entered) */
							if ((uint16_t) (a->cur.reads[q].addr - a->entrySp + 8) >= 16) {
								hd->rd8[hd->nrd8++] = a->cur.reads[q].addr;
							}
						}
					}
					a->prev = a->cur;
					a->havePrev = 1;
					/* idleskip: this iteration repeated the one before (idle), or stepped a counter as that one did, and no
					 * event of the core (a line or mode change, a timer tick, an interrupt request) was run during it:
					 * the machine is as at its start, but for the time and the counter. Until the next event no clock
					 * changes and no interrupt is taken, so the iterations that end before it would repeat it again:
					 * they are not run, the time passes. A counter takes its steps; a register that ends the loop at a known
					 * value (the same the last two times it was left) is not stepped past the iteration before that. */
					uint64_t len = isTotal - a->t;
					if (isSkip && (c == IS_IDLE || c == IS_COUNT) && (isSkip == 2 || hd->key == isSkipKey) && !hcyc && !a->irq &&
					    isDeeper[a->ctx] == a->deeper && len > 0 && cpu->nextEvent > cpu->cycles &&
					    a->master == gb->timing.masterCycles &&
					    !cpu->irqPending &&			/* (an interrupt requested in its last instruction is taken now) */
					    core->frameCounter(core) < end) {	/* (not past where the scan stops) */
						uint64_t n = (uint64_t) (cpu->nextEvent - cpu->cycles - 1) / len;
						int cr = isCountReg(hd);
						if (c == IS_COUNT) {
							if (cr >= 0) {
								int d = hd->delta[cr];
								unsigned mask = cr ? 0xFFFF : 0xFF;
								unsigned curv = cr ? a->cur.r[cr] : a->cur.r[0] >> 8;
								/* (the head value of the iteration starting now: one step on) */
								curv = (curv + d) & mask;
								if (hd->nExit < 2) {
									n = 0;
								} else if (hd->exitVal[0] == hd->exitVal[1]) {
									unsigned togo = d > 0 ? (hd->exitVal[0] - curv) & mask : (curv - hd->exitVal[0]) & mask;
									unsigned ad = d > 0 ? d : -d;
									uint64_t steps = togo % ad ? 0 : togo / ad;
									n = steps > 1 && n > steps - 1 ? steps - 1 : steps > 1 ? n : 0;
								}
							} else if (!hd->cell || hd->cell >= 0xFF00 || hd->cell < 0x8000) {
								n = 0;		/* (sp, a hardware register) */
							}
						}
						if (c == IS_COUNT && n) {
							/* (a counter's A and flags are those of the last iteration run: the last one before the event
							 * is run, so they are right again before an interrupt can see them) */
							--n;
						}
						if (n) {
							if (c == IS_COUNT && cr == 0) {
								cpu->a += n * hd->delta[0];
							} else if (c == IS_COUNT && cr == 1) {
								cpu->bc += n * hd->delta[1];
							} else if (c == IS_COUNT && cr == 2) {
								cpu->de += n * hd->delta[2];
							} else if (c == IS_COUNT && cr == 3) {
								cpu->hl += n * hd->delta[3];
							} else if (c == IS_COUNT) {
								core->rawWrite8(core, hd->cell, -1, (uint8_t) (core->rawRead8(core, hd->cell, -1) + n * hd->delta[4]));
							}
							if (c == IS_COUNT && cr > 0) {
								a->prev.r[cr] += n * hd->delta[cr];
							} else if (c == IS_COUNT && cr == 0) {
								a->prev.r[0] += (n * hd->delta[0]) << 8;
							}
							cpu->cycles += n * len;
							isTotal += n * len;
							t += n * len;
							hd->cyc[c] += n * len;
							isCredCyc[a->ctx] += n * len;
							hd->skipped += n;
							isSkipIters += n;
							++isSkipChunks;
						}
					}
					isStartIter(a, cpu);
				} else if (isDepth < IS_DEPTH) {
					struct isAct* a = &isStack[isDepth++];
					struct isHead* hd = isFind(key);
					a->hd = hd;
					a->ctx = isCtx;
					a->havePrev = 0;
					a->entrySp = nsp;
					hd->vec = isCtx ? isCtxVec[isCtx] : 0;
					++hd->entries;
					if (!hd->code) {
						/* its bytes now, while they are there: a multicart maps other ROM to the address later, code
						 * in RAM is overwritten */
						uint16_t ha = key >> 16 & 0xFFFF;
						uint8_t eop = code8(core, hd->end);
						hd->codeLen = hd->end >= ha && hd->end - ha < 256 ? hd->end - ha + (eop == 0xE9 ? 1 : eop >= 0xC0 ? 3 : 2) : 0;
						hd->code = malloc(hd->codeLen + 1);
						for (int j = 0; j < hd->codeLen; ++j) {
							hd->code[j] = code8(core, (uint16_t) (ha + j));
						}
					}
					/* the word on the stack, if a call or rst stands before that address */
					uint16_t ra = core->rawRead8(core, nsp, -1) | core->rawRead8(core, (nsp + 1) & 0xFFFF, -1) << 8;
					uint8_t c3 = code8(core, (ra - 3) & 0xFFFF), c1 = code8(core, (ra - 1) & 0xFFFF);
					hd->caller = (ra < 0x8000 || (ra >= 0xC000 && ra < 0xE000) || ra >= 0xFF80) &&
					             (c3 == 0xCD || (c3 & 0xE7) == 0xC4 || (c1 & 0xC7) == 0xC7) ? ra : 0;
					hd->ime |= gb->memory.ime ? 2 : 1;
					hd->ie = gb->memory.ie;
					int depth = 0;
					for (int j = isDepth - 1; j >= 0 && isStack[j].ctx == isCtx; --j, ++depth);
					if (depth > hd->depth) {
						hd->depth = depth;
					}
					isStartIter(a, cpu);
				}
			}
		}
		pc = npc;
		sp = nsp;
		op = code8(core, pc);
	}
	isLastPc = pc;
	isLastSp = sp;
	cpu->memory.load8 = isLoad8;
	cpu->memory.store8 = isStore8;
}
static int isCmp(const void* a, const void* b) {
	const struct isHead* x = *(const struct isHead* const*) a;
	const struct isHead* y = *(const struct isHead* const*) b;
	uint64_t fx = x->cyc[1] + x->cyc[2] + x->cyc[3], fy = y->cyc[1] + y->cyc[2] + y->cyc[3];
	return fx < fy ? 1 : fx > fy ? -1 : x->key < y->key ? -1 : x->key > y->key;
}
static void idleReport(struct mCore* core, const char* path) {
	FILE* f = fopen(path, "w");
	if (!f || !isTab) {
		printf("error cannot write %s\n", path);
		if (f) {
			fclose(f);
		}
		return;
	}
	struct isHead** list = malloc(sizeof(*list) * IS_HASH);
	int n = 0;
	for (int i = 0; i < IS_HASH; ++i) {
		if (isTab[i].key != ~0ULL) {
			list[n++] = &isTab[i];
		}
	}
	qsort(list, n, sizeof(*list), isCmp);
	fprintf(f, "total %llu isr %llu halt %llu frames %llu heads %d ins %llu\n", (unsigned long long) isTotal,
	        (unsigned long long) isIsrT, (unsigned long long) isHaltT, (unsigned long long) isFrames, n,
	        (unsigned long long) isInsAll);
	for (int i = 0; i < n; ++i) {
		struct isHead* e = list[i];
		uint16_t a = e->key >> 16 & 0xFFFF;
		fprintf(f, "%02x:%04x end %04x vec %02x entries %llu irqs %llu halt %llu ime %u ie %02x depth %u caller %04x skipped %llu",
		        (unsigned) (e->key >> 32), a, e->end, e->vec, (unsigned long long) e->entries, (unsigned long long) e->irqs,
		        (unsigned long long) e->haltCyc, e->ime, e->ie, e->depth, e->caller, (unsigned long long) e->skipped);
		const char* kn[] = { "work", "idle", "count", "linear" };
		for (int k = 0; k < IS_KINDS; ++k) {
			fprintf(f, " %s %llu %llu %llu", kn[k], (unsigned long long) e->n[k], (unsigned long long) e->cyc[k],
			        (unsigned long long) e->ins[k]);
		}
		fprintf(f, " ev");
		for (int j = 0; j < 8; ++j) {
			fprintf(f, " %u", e->ev[j]);
		}
		fprintf(f, " exits");
		int nx = 0;
		for (int j = 0; j < 4; ++j) {
			if (e->exits[j].n) {
				uint32_t w = isIsrWrote[e->exits[j].addr] ? isWriter[e->exits[j].addr] : 0;
				fprintf(f, "%s%04x:%u:%02x>%02x:%02x:%04x", nx++ ? "," : " ", e->exits[j].addr, e->exits[j].n, e->exits[j].from,
				        e->exits[j].to, w >> 16, w & 0xFFFF);
			}
		}
		if (!nx) {
			fprintf(f, " -");
		}
		fprintf(f, " bytes ");
		int len = e->code ? e->codeLen : 0;
		for (int j = 0; j < len; ++j) {
			fprintf(f, "%02x", e->code[j]);
		}
		fprintf(f, "%s reads", len ? "" : "-");
		for (int j = 0; j < e->nrd8; ++j) {
			uint32_t w = isIsrWrote[e->rd8[j]] ? isWriter[e->rd8[j]] : 0;
			fprintf(f, "%s%04x:%02x:%04x", j ? "," : " ", e->rd8[j], w >> 16, w & 0xFFFF);
		}
		fprintf(f, "%s path", e->nrd8 ? "" : " -");
		for (int j = 0; j < e->npath; ++j) {
			fprintf(f, "%s%02x:%04x:%02x%02x%02x", j ? "," : " ", e->path[j] >> 16, e->path[j] & 0xFFFF,
				e->pathOp[j][0], e->pathOp[j][1], e->pathOp[j][2]);
			if (e->pathPer[j]) {
				fprintf(f, "*%u*%u", e->pathPer[j], e->pathRep[j]);
			}
		}
		fprintf(f, "%s\n", !e->npath ? " -" : e->pathMore ? ",+" : "");
	}
	free(list);
	fclose(f);
}

/* mGBA knows a Sachen cartridge by three bytes where that mapper keeps its second, scrambled logo. A licensed game can
 * have those bytes in its data (Thunder Blast Man (J) at $0184, $0194, $01c4) and is then run with Sachen's mapper,
 * which it does not survive. A Sachen cartridge cannot have the Nintendo logo in plain at $0104: that is what its
 * mapper is for. So with the whole logo in plain the header's mapper is taken instead */
static void notSachen(struct mCore* core) {
	static const uint8_t logo[48] = {
		0xCE, 0xED, 0x66, 0x66, 0xCC, 0x0D, 0x00, 0x0B, 0x03, 0x73, 0x00, 0x83, 0x00, 0x0C, 0x00, 0x0D,
		0x00, 0x08, 0x11, 0x1F, 0x88, 0x89, 0x00, 0x0E, 0xDC, 0xCC, 0x6E, 0xE6, 0xDD, 0xDD, 0xD9, 0x99,
		0xBB, 0xBB, 0x67, 0x63, 0x6E, 0x0E, 0xEC, 0xCC, 0xDD, 0xDC, 0x99, 0x9F, 0xBB, 0xB9, 0x33, 0x3E
	};
	struct GB* gb = core->board;
	struct GBMemory* m = &gb->memory;
	if ((m->mbcType != GB_UNL_SACHEN_MMC1 && m->mbcType != GB_UNL_SACHEN_MMC2) || !m->rom || m->romSize < 0x150 ||
	    memcmp(&m->rom[0x104], logo, sizeof(logo))) {
		return;
	}
	int type = m->rom[0x147];
	m->mbcType = type == 0 || type == 8 || type == 9 ? GB_MBC_NONE : type >= 1 && type <= 3 ? GB_MBC1 :
	             type == 5 || type == 6 ? GB_MBC2 : type >= 0x0B && type <= 0x0D ? GB_MMM01 :
	             type == 0x0F || type == 0x10 ? GB_MBC3_RTC : type >= 0x11 && type <= 0x13 ? GB_MBC3 :
	             type >= 0x1C && type <= 0x1E ? GB_MBC5_RUMBLE : GB_MBC5;
	audioCore = core;
	core->reset(core);	/* (the mapper is set up again, now by that type) */
}

/* the watchdog (see the top): a tick every second of CPU time while a command runs; the frame counter must move
 * within wdLimit of them */
static struct mCore* wdCore;
static volatile sig_atomic_t wdBusy;
static int wdLimit = 30, wdStill;
static uint32_t wdFrame;
static void wdTick(int sig) {
	(void) sig;
	if (!wdBusy || !wdCore) {
		return;
	}
	uint32_t frame = ((struct GB*) wdCore->board)->video.frameCounter;
	if (frame != wdFrame) {
		wdFrame = frame;
		wdStill = 0;
	} else if (++wdStill >= wdLimit) {
		char msg[160];
		int n = snprintf(msg, sizeof(msg), "error the core does not come back: %d s of CPU time without a frame (frame %u, pc %04x)\n",
		                 wdLimit, (unsigned) frame, ((struct SM83Core*) wdCore->cpu)->pc);
		if (write(1, msg, n) < 0) {
		}
		_exit(3);
	}
}

int main(int argc, char** argv) {
	if (argc < 3) {
		fprintf(stderr, "usage: %s ROM.gb DMG|SGB|CGB|AGB [SAVE]\n", argv[0]);
		return 1;
	}
	mLogSetDefaultLogger(&logger);
	struct mCore* core = mCoreFind(argv[1]);
	if (!core) {
		/* (mGBA knows a GB ROM by its logo: an unlicensed cartridge with another one is a GB ROM all the same) */
		core = GBCoreCreate();
	}
	if (!core || !core->init(core)) {
		fprintf(stderr, "cannot create core\n");
		return 1;
	}
	mCoreInitConfig(core, NULL);
	/* every header combination maps to the requested model */
	const char* keys[] = { "gb.model", "sgb.model", "cgb.model", "cgb.hybridModel", "cgb.sgbModel" };
	for (size_t i = 0; i < sizeof(keys) / sizeof(*keys); ++i) {
		mCoreConfigSetValue(&core->config, keys[i], argv[2]);
	}
	mCoreConfigSetIntValue(&core->config, "sgb.borders", 0);
	mCoreConfigSetIntValue(&core->config, "skipBios", 1);
	core->setVideoBuffer(core, video, 256);
	if (!mCoreLoadFile(core, argv[1])) {
		/* (refused for its logo: loaded as it is, if it has the size of a ROM) */
		struct VFile* rom = VFileOpen(argv[1], O_RDONLY);
		if (!rom || rom->size(rom) < 0x8000 || !core->loadROM(core, rom)) {
			fprintf(stderr, "cannot load %s\n", argv[1]);
			return 1;
		}
	}
	mCoreLoadConfig(core);
	if (argc > 3) {
		/* load the save into memory so the file itself is never written */
		struct VFile* f = VFileOpen(argv[3], O_RDONLY);
		struct VFile* mem = f ? VFileMemChunk(NULL, f->size(f)) : NULL;
		if (!mem) {
			fprintf(stderr, "cannot read %s\n", argv[3]);
			return 1;
		}
		char buf[4096];
		ssize_t n;
		while ((n = f->read(f, buf, sizeof(buf))) > 0) {
			mem->write(mem, buf, n);
		}
		f->close(f);
		mem->seek(mem, 0, SEEK_SET);
		core->loadSave(core, mem);
	}
	core->reset(core);
	notSachen(core);
	{ struct GBVideoRenderer* v = ((struct GB*) core->board)->video.renderer; malZeile = v->drawRange; v->drawRange = ((struct GB*) core->board)->model < GB_MODEL_CGB ? malGrau : malAlle; }	/* (as the GB does it where mGBA does not: bildspeicher.h) */
	if (getenv("OHNE")) {		/* a picture without sprites (obj), window (win) or background (bg) */
		struct GBVideoRenderer* r = ((struct GB*) core->board)->video.renderer; const char* o = getenv("OHNE");
		if (!strcmp(o, "obj")) r->disableOBJ = true; else if (!strcmp(o, "win")) r->disableWIN = true; else r->disableBG = true;
	}

	char line[1024];
	setvbuf(stdout, NULL, _IOLBF, 0);
	wdCore = core;
	if (getenv("GBREF_WATCHDOG")) {
		wdLimit = atoi(getenv("GBREF_WATCHDOG"));
	}
	if (wdLimit > 0) {
		struct itimerval tick = { { 1, 0 }, { 1, 0 } };
		signal(SIGVTALRM, wdTick);
		setitimer(ITIMER_VIRTUAL, &tick, NULL);
	}
	while (wdBusy = 0, fgets(line, sizeof(line), stdin)) {
		char cmd[32] = { 0 }, arg[900] = { 0 };
		int n = sscanf(line, "%31s %899s", cmd, arg);
		wdStill = 0;
		wdFrame = core->frameCounter(core);
		wdBusy = 1;
		if (!strcmp(cmd, "frames") && n >= 2) {
			uint32_t end = core->frameCounter(core) + strtoul(arg, NULL, 10);
			while (core->frameCounter(core) < end) {
				core->runFrame(core);
			}
		} else if (!strcmp(cmd, "bild")) {	/* VON BIS KEYS OUT : runs to GB frame BIS with the keys of the file KEYS (GB frame, mask in hex, a line each: set when that frame is over), from VON on every picture (bildspeicher.h),
			 * and OUT.st: what the GB has at the end of every frame: u32 frame, u64 checksum of the VRAM, FF40-FF4F, 160 bytes of OAM, 128 of palettes, 154 words: the registers written in every line */
			unsigned long von, bis; char tas[400], out[400];
			if (sscanf(line, "%*s %lu %lu %399s %399s", &von, &bis, tas, out) == 4) {
				static unsigned long tf[6000], tk[6000]; int tn = 0, ti = 0; FILE* t = fopen(tas, "r"); struct GB* gb = core->board; char p[420]; unsigned w, h;
				while (t && tn < 6000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				struct Bilder* b = bilderAuf(out); snprintf(p, sizeof(p), "%s.st", out); FILE* st = fopen(p, "wb"); bildAn = 1;
				for (;;) {
					uint32_t f = core->frameCounter(core);
					while (ti < tn && tf[ti] <= f) core->setKeys(core, tk[ti++]);
					if (f >= bis) break;
					memset(bildSchreibt, 0, sizeof(bildSchreibt)); core->runFrame(core); f = core->frameCounter(core); wdFrame = f; wdStill = 0;
					if (f < von) continue;
					core->desiredVideoDimensions(core, &w, &h); const uint32_t* q = (const uint32_t*) (w == 256 && h == 224 ? &video[40 * 256 + 48] : video); static uint16_t px[160 * 144];
					for (int y = 0; y < 144; ++y) for (int x = 0; x < 160; ++x) px[y * 160 + x] = bild15(q[y * 256 + x]);
					bildDazu(b, f, px);
					struct Stand o; memset(&o, 0, sizeof(o)); o.f = f; o.v = summe(gb->video.vram, gb->model >= GB_MODEL_CGB ? 0x4000 : 0x2000);
					for (int i = 0; i < 16; ++i) o.r[i] = gb->memory.io[0x40 + i];
					o.r[4] = gb->video.ly; memcpy(o.oam, gb->video.oam.raw, 160); memcpy(o.pal, gb->video.palette, 128); memcpy(o.s, bildSchreibt, sizeof(o.s)); standRam(&o, gb->video.vram, gb->memory.wram, gb->memory.wram + 0x2000, gb->memory.hram, gb->model >= GB_MODEL_CGB); fwrite(&o, sizeof(o), 1, st);
				}
				bildAn = 0; bilderZu(b); fclose(st); printf("%u\n", core->frameCounter(core));
			}
		} else if (!strcmp(cmd, "zustand")) {	/* KEYS OUT F F .. : the GB's memory when the GB frames F are over: OUT: a record each: u32 frame, FF40-FF4F, 160 OAM, 128 palettes, 16384 VRAM */
			char tas[400], out[400]; int off = 0;
			if (sscanf(line, "%*s %399s %399s%n", tas, out, &off) == 2) {
				static unsigned long tf[6000], tk[6000]; int tn = 0, ti = 0; FILE* t = fopen(tas, "r"); struct GB* gb = core->board; char* p = line + off; unsigned long ziel; int m = 0; FILE* o = fopen(out, "wb");
				while (t && tn < 6000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				while (sscanf(p, "%lu%n", &ziel, &m) == 1) {
					p += m;
					for (;;) {
						uint32_t f = core->frameCounter(core);
						if (f >= ziel) break;
						while (ti < tn && tf[ti] <= f) core->setKeys(core, tk[ti++]);
						core->runFrame(core);
					}
					uint32_t f = core->frameCounter(core); uint8_t r[16]; for (int i = 0; i < 16; ++i) r[i] = gb->memory.io[0x40 + i];
					fwrite(&f, 4, 1, o); fwrite(r, 1, 16, o); fwrite(gb->video.oam.raw, 1, 160, o); fwrite(gb->video.palette, 1, 128, o); fwrite(gb->video.vram, 1, 0x4000, o);
				}
				fclose(o);
			}
		} else if (!strcmp(cmd, "hashlines")) {	/* N PFAD : N Bilder, je Bild eine Zeile */
			unsigned long nn; char path[900]; unsigned w, h;
			if (sscanf(line, "%*s %lu %899s", &nn, path) == 2) {
				FILE* f = fopen(path, "ab"); FILE* raw = getenv("ROH") ? fopen(getenv("ROH"), "ab") : NULL;
				while (nn--) {
					core->runFrame(core); core->desiredVideoDimensions(core, &w, &h);
					zeilenhash(f, core->frameCounter(core), (const uint32_t*) (w == 256 && h == 224 ? &video[40 * 256 + 48] : video), 256, W, H);
					if (raw) {
						static uint16_t r5[160 * 144]; const uint32_t* p = (const uint32_t*) (w == 256 && h == 224 ? &video[40 * 256 + 48] : video);
						for (int y = 0; y < 144; ++y) for (int x = 0; x < 160; ++x) { uint32_t c = p[y * 256 + x]; r5[y * 160 + x] = (c >> 3 & 31) << 10 | (c >> 11 & 31) << 5 | (c >> 19 & 31); }
						fwrite(r5, 2, 160 * 144, raw);
					}
				}
				if (raw) fclose(raw);
				fclose(f);
			}
		} else if (!strcmp(cmd, "frame")) {
			printf("%u\n", core->frameCounter(core));
		} else if (!strcmp(cmd, "keys") && n >= 2) {
			core->setKeys(core, strtoul(arg, NULL, 16));
		} else if (!strcmp(cmd, "shot") && n >= 2) {
			unsigned w, h;
			core->desiredVideoDimensions(core, &w, &h);
			/* SGB games may still render the 256x224 border frame: the GB screen sits at (48,40) */
			const color_t* px = w == 256 && h == 224 ? &video[40 * 256 + 48] : video;
			if (!(w == W && h == H) && !(w == 256 && h == 224)) {
				printf("error shot %ux%u\n", w, h);
			} else if (!writePNG(arg, (const uint32_t*) px, W, H, 256)) {
				printf("error shot %ux%u\n", w, h);
			}
		} else if (!strcmp(cmd, "vram") && n >= 2) {
			struct GB* gb = core->board;
			FILE* f = fopen(arg, "wb");
			if (!f || fwrite(gb->video.vram, 1, 0x4000, f) != 0x4000) {
				printf("error cannot write %s\n", arg);
			}
			if (f) {
				fclose(f);
			}
		} else if (!strcmp(cmd, "peek") && n >= 2) {
			unsigned long len = 1;
			sscanf(line, "%*s %*s %lu", &len);
			for (unsigned long i = 0; i < len; ++i) {
				printf("%02x", core->rawRead8(core, (strtoul(arg, NULL, 16) + i) & 0xFFFF, -1));
			}
			printf("\n");
		} else if (!strcmp(cmd, "poke") && n >= 2) {
			unsigned v = 0;
			sscanf(line, "%*s %*s %x", &v);
			core->rawWrite8(core, strtoul(arg, NULL, 16) & 0xFFFF, -1, v);
		} else if (!strcmp(cmd, "sram") && n >= 2) {
			struct GB* gb = core->board;
			FILE* f = fopen(arg, "wb");
			if (!f || fwrite(gb->memory.sram, 1, gb->sramSize, f) != gb->sramSize) {
				printf("error cannot write %s\n", arg);
			}
			if (f) {
				fclose(f);
			}
		} else if (!strcmp(cmd, "huc3log") && n >= 2) {
			char path[900] = { 0 };
			sscanf(line, "%*s %*s %899s", path);
			FILE* f = fopen(path, "a");
			struct GB* gb = core->board;
			struct GBHuC3State* st = &gb->memory.mbcState.huc3;
			uint32_t end = core->frameCounter(core) + strtoul(arg, NULL, 10);
			uint8_t last[3] = { st->mode, st->value, st->index };
			while (f && core->frameCounter(core) < end) {
				uint16_t pc = gb->cpu->pc;
				step1(core);
				if (st->mode != last[0] || st->value != last[1] || st->index != last[2]) {
					last[0] = st->mode;
					last[1] = st->value;
					last[2] = st->index;
					fprintf(f, "%u %u %04x %02x %02x %02x\n", core->frameCounter(core), gb->memory.io[GB_REG_LY], pc,
					        st->mode, st->value, st->index);
				}
			}
			if (f) {
				fclose(f);
			}
		} else if (!strcmp(cmd, "cgbpal")) {
			struct GB* gb = core->board;
			for (int i = 0; i < 64; ++i) {
				printf("%04x%c", gb->video.palette[i], i == 63 ? '\n' : ' ');
			}
		} else if (!strcmp(cmd, "iolog") && n >= 2) {
			char path[900] = { 0 };
			unsigned lo = 0, hi = 0;
			sscanf(line, "%*s %*s %899s %x %x", path, &lo, &hi);
			FILE* f = fopen(path, "a");
			struct GB* gb = core->board;
			struct SM83Core* cpu = core->cpu;
			uint32_t end = core->frameCounter(core) + strtoul(arg, NULL, 10);
			while (f && core->frameCounter(core) < end) {
				uint8_t v;
				uint16_t pc = cpu->pc;
				int addr = cpu->executionState == SM83_CORE_FETCH ? ioTarget(core, cpu, &v, lo, hi) : -1;
				uint8_t ly = gb->memory.io[GB_REG_LY];
				uint32_t fr = core->frameCounter(core);
				step1(core);
				if (addr >= 0) {
					fprintf(f, hi ? "%u %u %04x %04x %02x\n" : "%u %u %04x %02x %02x\n", fr, ly, pc, hi ? addr : addr & 0xFF, v);
				}
			}
			if (f) {
				fclose(f);
			} else {
				printf("error cannot open %s\n", path);
			}
		} else if (!strcmp(cmd, "pclog") && n >= 2) {
			char path[900] = { 0 };
			unsigned lo = 0, hi = 0xFFFF;
			sscanf(line, "%*s %*s %899s %x %x", path, &lo, &hi);
			FILE* f = fopen(path, "a");
			struct GB* gb = core->board;
			struct SM83Core* cpu = core->cpu;
			uint32_t end = core->frameCounter(core) + strtoul(arg, NULL, 10);
			while (f && core->frameCounter(core) < end) {
				if (cpu->executionState == SM83_CORE_FETCH && cpu->pc >= lo && cpu->pc <= hi) {
					fprintf(f, "%u %u %04x %02x %04x %d\n", core->frameCounter(core), gb->memory.io[GB_REG_LY], cpu->pc, cpu->a, cpu->sp, (int) mTimingCurrentTime(&gb->timing));
				}
				step1(core);
			}
			if (f) {
				fclose(f);
			} else {
				printf("error cannot open %s\n", path);
			}
		} else if (!strcmp(cmd, "idlescan") && n >= 2) {
			idleScan(core, strtoul(arg, NULL, 10));
		} else if (!strcmp(cmd, "idlereport") && n >= 2) {
			idleReport(core, arg);
		} else if (!strcmp(cmd, "idlereset")) {
			isReset();
		} else if (!strcmp(cmd, "idleskip") && n >= 2) {
			unsigned bank = 0, head = 0, end = 0;
			if (!strcmp(arg, "off")) {
				isSkip = 0;
			} else if (!strcmp(arg, "all")) {
				isSkip = 2;
			} else if (sscanf(arg, "%x:%x-%x", &bank, &head, &end) == 3) {
				isSkip = 1;
				isSkipKey = (uint64_t) bank << 32 | (uint32_t) head << 16 | end;
			} else {
				printf("error idleskip off|all|BANK:HEAD-END\n");
			}
		} else if (!strcmp(cmd, "statehash")) {
			/* the whole machine: the serialized state (CPU, timing, memory, video, sound) and the cartridge RAM */
			size_t size = core->stateSize(core);
			uint8_t* buf = calloc(1, size);
			uint64_t h = 1469598103934665603ULL;
			core->saveState(core, buf);
			for (size_t i = 0; i < size; ++i) {
				h = (h ^ buf[i]) * 1099511628211ULL;
			}
			free(buf);
			struct GB* gb = core->board;
			for (size_t i = 0; gb->memory.sram && i < gb->sramSize; ++i) {
				h = (h ^ gb->memory.sram[i]) * 1099511628211ULL;
			}
			/* (and when the cartridge clock was last latched: the registers move on from there) */
			uint64_t latch = gb->memory.rtcLastLatch;
			for (int i = 0; i < 8; ++i) {
				h = (h ^ (uint8_t) (latch >> (i * 8))) * 1099511628211ULL;
			}
			printf("%016llx\n", (unsigned long long) h);
		} else if ((!strcmp(cmd, "ssave") || !strcmp(cmd, "sload")) && n >= 2) {
			/* the machine (serialized state and cartridge RAM) to or from a slot in memory */
			static struct { void* state; uint8_t* sram; size_t sramSize; time_t rtcLastLatch; } slots[64];
			struct GB* gb = core->board;
			unsigned i = strtoul(arg, NULL, 10);
			if (i >= 64) {
				printf("error slot 0-63\n");
			} else if (cmd[1] == 's') {
				free(slots[i].state);
				free(slots[i].sram);
				slots[i].state = calloc(1, core->stateSize(core));
				core->saveState(core, slots[i].state);
				/* (the cartridge RAM as the mapper holds it: the state does not carry it) */
				slots[i].sramSize = gb->memory.sram ? gb->sramSize : 0;
				slots[i].sram = malloc(slots[i].sramSize + 1);
				memcpy(slots[i].sram, gb->memory.sram, slots[i].sramSize);
				/* (nor, for an MBC3 whose header names no clock, when its clock was last latched: the mapper latches
				 * one all the same. Left to the reset, the clock of such a game jumped by the time the run before
				 * had taken) */
				slots[i].rtcLastLatch = gb->memory.rtcLastLatch;
			} else if (!slots[i].state) {
				printf("error empty slot\n");
			} else if ((gb->memory.sram ? gb->sramSize : 0) != slots[i].sramSize) {
				printf("error the cartridge RAM changed its size since the save\n");
			} else {
				/* (a reset first: what the state does not carry, such as the noise channel's own clock, is then the
				 * same whatever ran before) */
				core->reset(core);
				gb = core->board;
				if ((gb->memory.sram ? gb->sramSize : 0) == slots[i].sramSize) {
					memcpy(gb->memory.sram, slots[i].sram, slots[i].sramSize);
				}
				core->loadState(core, slots[i].state);
				((struct GB*) core->board)->memory.rtcLastLatch = slots[i].rtcLastLatch;
				isDepth = isCtx = isStarted = 0;	/* (idlescan: no loop is being run) */
			}
		} else if (!strcmp(cmd, "statedump") && n >= 2) {
			size_t size = core->stateSize(core);
			uint8_t* buf = calloc(1, size);
			core->saveState(core, buf);
			FILE* f = fopen(arg, "wb");
			if (!f || fwrite(buf, 1, size, f) != size) {
				printf("error cannot write %s\n", arg);
			}
			if (f) {
				fclose(f);
			}
			free(buf);
		} else if (!strcmp(cmd, "mapper")) {
			struct GBMemory* m = &((struct GB*) core->board)->memory;
			printf("%d %d\n", (int) m->mbcType, m->mbcRead && (m->mbcReadBank0 || m->mbcReadBank1) ? 1 : 0);
		} else if (!strcmp(cmd, "rtc") && n >= 2) {
			core->rtc.override = RTC_FAKE_EPOCH;	/* (the time runs with the frames, not with the host) */
			core->rtc.value = strtoll(arg, NULL, 10) * 1000;
			core->reset(core);	/* (the mapper notes the time at power-on) */
		} else if (!strcmp(cmd, "spin")) {
			for (volatile unsigned long i = 0;; ++i) {
			}
		} else if (!strcmp(cmd, "audiolog")) {
			char path[900];
			if (sscanf(line, "%*s %899s", path) == 1 && !audioWriteLog(path)) {
				printf("error\n");
			}
		} else if (!strcmp(cmd, "quit")) {
			break;
		} else if (cmd[0]) {
			printf("error unknown command\n");
		}
		printf("ok\n");
	}
	core->deinit(core);
	return 0;
}
