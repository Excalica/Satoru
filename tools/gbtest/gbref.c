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
 *   idlescan N PATH     run N GB frames one instruction at a time and write the loops found to PATH (idle loops:
 *                       see the comment above idleScan). Out: "total T isr I halt H frames N" then one line per loop
 *                       head, most idle cycles first. exits: ADDR:TIMES:FROM>TO:VECTOR:PC, the reads that changed when the
 *                       loop was left (VECTOR:PC: the interrupt routine and its instruction that wrote the cell, 00:0000 none)
 *   quit
 */
#include <mgba/core/core.h>
#include <mgba/core/config.h>
#include <mgba/core/log.h>
#include <mgba/internal/gb/gb.h>
#include <mgba/internal/gb/io.h>
#include <mgba/internal/sm83/sm83.h>
#include <mgba-util/vfs.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pngwrite.h"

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
static color_t video[256 * 224];

/* address a video register write by the instruction at PC goes to, or -1 */
static int ioTarget(struct mCore* core, struct SM83Core* cpu, uint8_t* value, unsigned lo, unsigned hi) {
	uint8_t op = core->rawRead8(core, cpu->pc, -1);
	int addr = -1;
	*value = cpu->a;
	if (op == 0xE0) {
		addr = 0xFF00 | core->rawRead8(core, cpu->pc + 1, -1);
	} else if (op == 0xE2) {
		addr = 0xFF00 | cpu->c;
	} else if (op == 0xEA) {
		addr = core->rawRead8(core, cpu->pc + 1, -1) | core->rawRead8(core, cpu->pc + 2, -1) << 8;
	} else if (op == 0x02) {
		addr = cpu->bc;
	} else if (op == 0x12) {
		addr = cpu->de;
	} else if (op == 0x22 || op == 0x32 || op == 0x77) {
		addr = cpu->hl;
	} else if (op == 0x36) {
		addr = cpu->hl;
		*value = core->rawRead8(core, cpu->pc + 1, -1);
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
		uint8_t cb = core->rawRead8(core, cpu->pc + 1, -1);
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

/* idlescan. A loop head is the target of a backward JR/JP. An iteration runs from one arrival at the head by a backward
 * jump to the next; interrupt routines inside it do not count (their cycles and writes are noted apart). An iteration is
 * idle when the registers at the head are as the iteration before's, nothing was written (or only the value already
 * there) and every address read gave the value it gave then, the clocks excepted (DIV, TIMA, IF, STAT, LY, the keys,
 * the serial port). A counter iteration differs from the one before only in one register (pair) or one written cell,
 * by the same step as the iteration before. When a loop is left, the read whose value changed in the last iteration
 * names what it waited for: ly (STAT/LY), timer (DIV/TIMA), if (IF/IE), keys (P1), isr (a cell an interrupt routine
 * wrote), other. */
#define IS_MAXACC 48
struct isAcc { uint16_t addr; uint8_t val; uint8_t old; };
struct isIter {
	uint16_t r[6];			/* af bc de hl sp, ime */
	int nreads, nwrites, overflow;
	struct isAcc reads[IS_MAXACC], writes[IS_MAXACC];
};
struct isHead {
	uint32_t key;			/* bank << 16 | addr, 0xFFFFFFFF: empty */
	uint16_t end;			/* the backward jump */
	uint64_t iters, idleIters, countIters, idleCyc, countCyc, workCyc, haltCyc;	/* (idle and counter cycles without HALT) */
	uint32_t ev[7];			/* exits: ly timer if keys isr other none */
	uint64_t entries;		/* times the loop was entered */
	uint16_t entrySp, caller;	/* at the last entry: SP, and the word on the stack (who called the loop's routine) */
	struct { uint16_t addr; uint8_t from, to; uint32_t n; } exits[4];	/* reads that changed when it was left */
	int havePrev, haveDelta;
	int32_t delta[7];
	struct isIter prev;
};
#define IS_HASH 65536
static struct isHead* isTab;
static int isInIsr;			/* depth of interrupt routines */
static uint16_t isIsrSp[16];
static struct isIter isCur;
static uint8_t* isIsrWrote;		/* per address: an interrupt routine wrote it */
static uint32_t* isWriter;		/* its vector << 16 | the PC of the write */
static uint16_t isPc, isVec[16];	/* the instruction being run, the vectors of the routines running */
static struct mCore* isCore;
static void (*isStore8)(struct SM83Core*, uint16_t, int8_t);
static uint8_t (*isLoad8)(struct SM83Core*, uint16_t);

static int isClock(uint16_t a) {
	return a == 0xFF00 || a == 0xFF01 || a == 0xFF02 || a == 0xFF04 || a == 0xFF05 || a == 0xFF0F || a == 0xFF41 || a == 0xFF44 || a == 0xFFFF;
}
static uint8_t isLoadHook(struct SM83Core* cpu, uint16_t a) {
	uint8_t v = isLoad8(cpu, a);
	if (!isInIsr && !isCur.overflow) {
		for (int i = 0; i < isCur.nreads; ++i) {
			if (isCur.reads[i].addr == a) {
				return v;
			}
		}
		if (isCur.nreads < IS_MAXACC) {
			isCur.reads[isCur.nreads].addr = a;
			isCur.reads[isCur.nreads++].val = v;
		} else {
			isCur.overflow = 1;
		}
	}
	return v;
}
static void isStoreHook(struct SM83Core* cpu, uint16_t a, int8_t v) {
	if (isInIsr) {
		isIsrWrote[a] = 1;
		isWriter[a] = (uint32_t) isVec[isInIsr - 1] << 16 | isPc;
	} else if (!isCur.overflow) {
		uint8_t old = isCore->rawRead8(isCore, a, -1);
		int i;
		for (i = 0; i < isCur.nwrites && isCur.writes[i].addr != a; ++i);
		if (i == isCur.nwrites) {
			if (i == IS_MAXACC) {
				isCur.overflow = 1;
				isStore8(cpu, a, v);
				return;
			}
			isCur.writes[i].addr = a;
			isCur.writes[i].old = old;
			++isCur.nwrites;
		}
		isCur.writes[i].val = v;
	}
	isStore8(cpu, a, v);
}
static struct isHead* isFind(uint32_t key) {
	uint32_t h = (key * 2654435761u) >> 16;
	for (;;) {
		struct isHead* e = &isTab[h & (IS_HASH - 1)];
		if (e->key == key) {
			return e;
		}
		if (e->key == 0xFFFFFFFF) {
			memset(e, 0, sizeof(*e));
			e->key = key;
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
/* what changed: index into ev for the first read of `it` whose value differs from `prev` */
static int isEvent(const struct isIter* prev, const struct isIter* it) {
	int best = 6;
	for (int i = 0; i < it->nreads; ++i) {
		uint8_t v;
		uint16_t a = it->reads[i].addr;
		if (!isReadVal(prev, a, &v) || v == it->reads[i].val) {
			continue;
		}
		int e = a == 0xFF41 || a == 0xFF44 ? 0 : a == 0xFF04 || a == 0xFF05 ? 1 : a == 0xFF0F || a == 0xFFFF ? 2 :
		        a == 0xFF00 ? 3 : isIsrWrote[a] ? 4 : 5;
		if (e < best) {
			best = e;
		}
	}
	return best;
}
/* 0 work, 1 idle, 2 counter */
static int isClassify(struct isHead* hd, const struct isIter* it) {
	const struct isIter* p = &hd->prev;
	if (it->overflow || p->overflow) {
		return 0;
	}
	for (int i = 0; i < it->nreads; ++i) {
		uint8_t v;
		uint16_t a = it->reads[i].addr;
		if (isClock(a)) {
			continue;
		}
		if (!isReadVal(p, a, &v) || v != it->reads[i].val) {
			/* a counter cell it writes itself is read back changed */
			int own = 0;
			for (int j = 0; j < it->nwrites; ++j) {
				own |= it->writes[j].addr == a;
			}
			if (!own) {
				return 0;
			}
		}
	}
	int32_t d[7] = { 0 };
	int nd = 0;
	for (int i = 0; i < 6; ++i) {
		d[i] = (int32_t) it->r[i] - (int32_t) p->r[i];
		nd += d[i] != 0 && i != 0;	/* (F follows A) */
	}
	if (it->r[0] >> 8 != p->r[0] >> 8) {
		++nd;
	}
	int effWrites = 0;
	for (int j = 0; j < it->nwrites; ++j) {
		if (it->writes[j].val != it->writes[j].old) {
			++effWrites;
			d[6] = (int32_t) it->writes[j].val - (int32_t) it->writes[j].old;
		}
	}
	if (!nd && !effWrites && it->r[0] == p->r[0]) {
		return 1;
	}
	if (nd + effWrites == 1 || (nd == 1 && it->r[0] != p->r[0] && !effWrites)) {
		int same = hd->haveDelta && !memcmp(d, hd->delta, sizeof(d));
		memcpy(hd->delta, d, sizeof(d));
		hd->haveDelta = 1;
		return same ? 2 : 0;
	}
	hd->haveDelta = 0;
	return 0;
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
	it->r[5] = cpu->irqh.setInterrupts ? ((struct GB*) isCore->board)->memory.ime : 0;
	it->nreads = it->nwrites = it->overflow = 0;
}
/* the loop is left: what it waited for, and the reads that changed */
static void isLeave(struct isHead* hd, const struct isIter* it) {
	if (!hd->havePrev || !(hd->idleIters || hd->countIters)) {
		return;
	}
	++hd->ev[isEvent(&hd->prev, it)];
	for (int i = 0; i < it->nreads; ++i) {
		uint8_t v;
		uint16_t a = it->reads[i].addr;
		if (!isReadVal(&hd->prev, a, &v) || v == it->reads[i].val) {
			continue;
		}
		int j, least = 0;
		for (j = 0; j < 4 && !(hd->exits[j].n && hd->exits[j].addr == a); ++j) {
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
			hd->exits[j].addr = a;
		}
		++hd->exits[j].n;
		hd->exits[j].from = v;
		hd->exits[j].to = it->reads[i].val;
	}
}
static int isCmp(const void* a, const void* b) {
	const struct isHead* x = *(const struct isHead* const*) a;
	const struct isHead* y = *(const struct isHead* const*) b;
	uint64_t fx = x->idleCyc + x->countCyc, fy = y->idleCyc + y->countCyc;
	return fx < fy ? 1 : fx > fy ? -1 : 0;
}
static void idleScan(struct mCore* core, uint32_t frames, const char* path) {
	struct GB* gb = core->board;
	struct SM83Core* cpu = core->cpu;
	FILE* f = fopen(path, "w");
	if (!f) {
		printf("error cannot open %s\n", path);
		return;
	}
	isCore = core;
	if (!isTab) {
		isTab = malloc(sizeof(*isTab) * IS_HASH);
		isIsrWrote = calloc(65536, 1);
		isWriter = calloc(65536, sizeof(*isWriter));
	}
	memset(isTab, 0xFF, sizeof(*isTab) * IS_HASH);
	isLoad8 = cpu->memory.load8;
	isStore8 = cpu->memory.store8;
	cpu->memory.load8 = isLoadHook;
	cpu->memory.store8 = isStoreHook;
	isInIsr = 0;
	struct isHead* head = NULL;	/* loop being run */
	uint64_t headT = 0, isrT = 0, isrAtHead = 0, haltT = 0, haltAtHead = 0, t0 = mTimingGlobalTime(&gb->timing);
	uint32_t end = core->frameCounter(core) + frames;
	uint16_t pc = cpu->pc, sp = cpu->sp;
	uint8_t op = core->rawRead8(core, pc, -1);
	uint64_t t = t0;
	isSnap(cpu, &isCur);
	while (core->frameCounter(core) < end) {
		isPc = pc;
		int wasHalted = cpu->halted || op == 0x76;	/* (a HALT may sleep within its own step) */
		core->step(core);
		uint64_t nt = mTimingGlobalTime(&gb->timing);
		uint64_t dt = nt - t;
		t = nt;
		if (wasHalted) {
			haltT += dt;
		}
		if (isInIsr) {
			isrT += dt;
		}
		uint16_t npc = cpu->pc, nsp = cpu->sp;
		/* an interrupt was taken: at a vector, 2 bytes pushed, not by call or rst */
		int isCall = (op & 0xC7) == 0xC4 || op == 0xCD || (op & 0xC7) == 0xC7;
		if (npc >= 0x40 && npc <= 0x60 && !(npc & 7) && nsp == (uint16_t) (sp - 2) && !isCall && isInIsr < 16) {
			isVec[isInIsr] = npc;
			isIsrSp[isInIsr++] = sp;
		} else if (isInIsr && nsp == isIsrSp[isInIsr - 1] && (op == 0xC9 || op == 0xD9)) {
			--isInIsr;
		} else if (!isInIsr && isBackJump(op) && npc <= pc && !wasHalted) {
			uint32_t key = (npc >= 0x4000 && npc < 0x8000 ? (uint32_t) gb->memory.currentBank << 16 : 0) | npc;
			uint64_t hcyc = haltT - haltAtHead;
			uint64_t cyc = nt - headT - (isrT - isrAtHead) - hcyc;
			if (head && head->key == key) {
				int c = head->havePrev ? isClassify(head, &isCur) : 0;
				++head->iters;
				head->haltCyc += hcyc;
				if (c == 1) {
					++head->idleIters;
					head->idleCyc += cyc;
				} else if (c == 2) {
					++head->countIters;
					head->countCyc += cyc;
				} else {
					head->workCyc += cyc;
				}
			} else {
				if (head) {
					isLeave(head, &isCur);
				}
				head = isFind(key);
				head->end = pc;
				head->havePrev = 0;
				++head->entries;
				head->entrySp = nsp;
				head->caller = core->rawRead8(core, nsp, -1) | core->rawRead8(core, (nsp + 1) & 0xFFFF, -1) << 8;
			}
			head->prev = isCur;
			head->havePrev = 1;
			headT = nt;
			isrAtHead = isrT;
			haltAtHead = haltT;
			isSnap(cpu, &isCur);
		}
		if (head && !isInIsr && (npc < (head->key & 0xFFFF) || npc > head->end) && nsp >= head->entrySp) {
			isLeave(head, &isCur);
			head = NULL;
		}
		pc = npc;
		sp = nsp;
		op = core->rawRead8(core, pc, -1);
	}
	cpu->memory.load8 = isLoad8;
	cpu->memory.store8 = isStore8;
	uint64_t total = t - t0;
	struct isHead** list = malloc(sizeof(*list) * IS_HASH);
	int n = 0;
	for (int i = 0; i < IS_HASH; ++i) {
		if (isTab[i].key != 0xFFFFFFFF) {
			list[n++] = &isTab[i];
		}
	}
	qsort(list, n, sizeof(*list), isCmp);
	fprintf(f, "total %llu isr %llu halt %llu frames %u heads %d\n", (unsigned long long) total, (unsigned long long) isrT,
	        (unsigned long long) haltT, frames, n);
	for (int i = 0; i < n; ++i) {
		struct isHead* e = list[i];
		uint16_t a = e->key & 0xFFFF;
		fprintf(f, "%02x:%04x end %04x iters %llu idle %llu count %llu idlecyc %llu countcyc %llu workcyc %llu haltcyc %llu ev",
		        e->key >> 16, a, e->end, (unsigned long long) e->iters, (unsigned long long) e->idleIters,
		        (unsigned long long) e->countIters, (unsigned long long) e->idleCyc, (unsigned long long) e->countCyc,
		        (unsigned long long) e->workCyc, (unsigned long long) e->haltCyc);
		for (int j = 0; j < 7; ++j) {
			fprintf(f, " %u", e->ev[j]);
		}
		fprintf(f, " entries %llu caller %04x exits", (unsigned long long) e->entries, e->caller);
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
		int bank = a >= 0x4000 && a < 0x8000 ? (int) (e->key >> 16) : -1;
		uint8_t eop = core->rawRead8(core, e->end, bank);
		int len = e->end >= a && e->end - a < 256 ? e->end - a + (eop == 0xE9 ? 1 : eop >= 0xC0 ? 3 : 2) : 0;
		for (int j = 0; j < len; ++j) {
			fprintf(f, "%02x", core->rawRead8(core, a + j, bank));
		}
		fprintf(f, "\n");
	}
	free(list);
	fclose(f);
}

int main(int argc, char** argv) {
	if (argc < 3) {
		fprintf(stderr, "usage: %s ROM.gb DMG|SGB|CGB|AGB [SAVE]\n", argv[0]);
		return 1;
	}
	mLogSetDefaultLogger(&logger);
	struct mCore* core = mCoreFind(argv[1]);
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
		fprintf(stderr, "cannot load %s\n", argv[1]);
		return 1;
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

	char line[1024];
	setvbuf(stdout, NULL, _IOLBF, 0);
	while (fgets(line, sizeof(line), stdin)) {
		char cmd[32] = { 0 }, arg[900] = { 0 };
		int n = sscanf(line, "%31s %899s", cmd, arg);
		if (!strcmp(cmd, "frames") && n >= 2) {
			uint32_t end = core->frameCounter(core) + strtoul(arg, NULL, 10);
			while (core->frameCounter(core) < end) {
				core->runFrame(core);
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
				core->step(core);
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
				core->step(core);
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
				core->step(core);
			}
			if (f) {
				fclose(f);
			} else {
				printf("error cannot open %s\n", path);
			}
		} else if (!strcmp(cmd, "idlescan") && n >= 2) {
			char path[900] = { 0 };
			sscanf(line, "%*s %*s %899s", path);
			idleScan(core, strtoul(arg, NULL, 10), path);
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
