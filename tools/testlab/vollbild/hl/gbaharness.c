/* Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba). */
/* Headless GBA harness on libmgba. Line commands on stdin, each answered with output then "ok".
 * usage: gbaharness ROM.gba [SAVE.sav [SRAMKB]]   (SAVE is the GBA's battery save, kept across runs;
 *        SRAMKB 64 makes it 64KB of SRAM, like many flash carts, instead of mGBA's usual 32KB)
 *   frames N            run N video frames
 *   cycles              print exact GBA cycles since reset
 *   frame               print frame counter
 *   keys HEX            set GBA key mask (A=1 B=2 Sel=4 Start=8 R=10 L=20 U=40 D=80 RB=100 LB=200)
 *   r ADDR LEN          hex dump (bus view)
 *   w ADDR HEX          write bytes (bus view)
 *   shot PATH           write current 240x160 frame as PNG
 *   profile N PATH      step N frames instruction by instruction; write "pc cycles count" per PC
 *   until ADDR MAXFRAMES [REG DELTA HEXBYTE]  step until the executing PC == ADDR (and, if given,
 *                       byte at gprs[REG]+DELTA == HEXBYTE): "hit", or "timeout" after MAXFRAMES
 *   step N              execute N ARM instructions
 *   stepframes N        like frames, but stepped so idle time is accounted (see stats)
 *   stats               "total idle" GBA cycles over stepped execution since last stats; resets
 *   stepall 0|1         make "frames" step instructions too (so stack tracking covers everything)
 *   stackstats          lowest SP in user/system mode, lowest SP in IRQ mode, and PC/LR at the lowest
 *                       user SP, while stepping; resets
 *   trace ADDR MAXFRAMES  step until the executing PC == ADDR; print the last 64 instructions
 *                       before it (pc, cpsr, r0-r3, r9, sp, lr), then "hit" or "timeout"
 *   watch ADDR LEN MAXFRAMES  step until one of LEN (<=256) bytes at ADDR changes; print the PC that
 *                       changed it and r0-r15 before it ran, then "hit" or "timeout"
 *   gbtrace N PATH GPTR  step N frames; append one line per GB instruction Satoru dispatches
 *                       (an opcode handler of the table at GPTR = GLOBAL_PTR_BASE is entered):
 *                       "gbpc bank4base a f bc de hl sp" (hex), GB frame and line, to compare with gbref pclog
 *   dma                 per DMA channel: control, next source and next destination
 *   regs                r0-r15 and cpsr
 *   ssave SLOT / sload SLOT  save / restore the whole machine state in memory slot 0-15 (not the save file)
 *   keyplan PC ADDR F:KEYS,...  from now on set the keys (hex mask) when the code at PC is about to run and the word at
 *                       ADDR is F or more: Satoru's line144 and its GB frame, so that a key falls at the same place of
 *                       the GB frame in every build. Prints how many
 *   marks PC ADDR PC ADDR ...  from now on note for each PC (up to 8) the word at ADDR whenever the code there is about to
 *                       run, how often it ran and when last (a count of steps), for runlines. Prints how many
 *   runlines F ADDR MAXFRAMES X Y W H  step frames until the word at ADDR is F; for each a line: that word, per mark
 *                       "word:times:step", and a hash (5 bits a colour) of each of the H screen lines from Y on, columns X to X+W-1
 *   audiolog PATH       write the sound registers' writes since the start to PATH (audiolog.h; apurender makes the sound)
 *   tilt X Y            EverDrive GBA Pro tilt sensor on: SRAM stays 32KB below $0E008000, reads from
 *                       $8000 up are the tilt sensor (GBA tilt cart registers), writes there go to both;
 *                       X and Y are the sensor's raw 12-bit values from the next latch on
 *   quit
 */
#include <mgba/core/core.h>
#include <mgba/core/config.h>
#include <mgba/core/log.h>
#include <mgba/core/timing.h>
#include <stdarg.h>
#include <mgba/internal/arm/arm.h>
#include <mgba/internal/arm/isa-inlines.h>
#include <mgba/internal/gba/gba.h>
#include <mgba-util/vfs.h>
#include <zlib.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pngwrite.h"
#include "audiolog.h"

/* mGBA makes a byte written to a sound register into a write of its 16 bits, with the other byte as it reads:
 * the hardware takes only the byte. audioByte: the GB register of the byte being written, 0 a wider write */
static int audioByte;
static int audioSkip(int reg) { return audioByte && reg != audioByte; }
void __real_GBAIOWrite8(struct GBA* gba, uint32_t address, uint8_t value);
void __wrap_GBAIOWrite8(struct GBA* gba, uint32_t address, uint8_t value) {
	static const uint8_t gb[0x26] = {	/* GBA $60-$85 */
		0x10, 0, 0x11, 0x12, 0x13, 0x14, 0, 0, 0x16, 0x17, 0, 0, 0x18, 0x19, 0, 0,
		0x1A, 0, 0x1B, 0x1C, 0x1D, 0x1E, 0, 0, 0x20, 0x21, 0, 0, 0x22, 0x23, 0, 0,
		0x24, 0x25, 0, 0, 0x26, 0 };
	audioByte = address >= 0x60 && address < 0x86 ? gb[address - 0x60] : 0;
	__real_GBAIOWrite8(gba, address, value);
	audioByte = 0;
}
void __real_GBAAudioWriteSOUNDBIAS(struct GBAAudio* audio, uint16_t value);
void __wrap_GBAAudioWriteSOUNDBIAS(struct GBAAudio* audio, uint16_t value) {
	uint64_t t = mTimingGlobalTime(&audio->p->timing);
	audioNote(t, 0x88, value & 0xFF);
	audioNote(t, 0x89, value >> 8);
	__real_GBAAudioWriteSOUNDBIAS(audio, value);
}
void __real_GBAAudioWriteSOUNDCNT_HI(struct GBAAudio* audio, uint16_t value);
void __wrap_GBAAudioWriteSOUNDCNT_HI(struct GBAAudio* audio, uint16_t value) {
	uint64_t t = mTimingGlobalTime(&audio->p->timing);
	audioNote(t, 0x82, value & 0xFF);
	audioNote(t, 0x83, value >> 8);
	__real_GBAAudioWriteSOUNDCNT_HI(audio, value);
}
void __real_GBAAudioSampleFIFO(struct GBAAudio* audio, int fifoId, int32_t cycles);
void __wrap_GBAAudioSampleFIFO(struct GBAAudio* audio, int fifoId, int32_t cycles) {
	struct GBAAudioFIFO* f = &audio->chA;
	if (!fifoId) {
		uint32_t w = f->internalRemaining || f->fifoRead == f->fifoWrite ? f->internalSample : f->fifo[f->fifoRead];
		audioNote(mTimingGlobalTime(&audio->p->timing), 0xA0, w & 0xFF);
	}
	__real_GBAAudioSampleFIFO(audio, fifoId, cycles);
}
void __real_GBAAudioWriteSOUND3CNT_HI(struct GBAAudio* audio, uint16_t value);
void __wrap_GBAAudioWriteSOUND3CNT_HI(struct GBAAudio* audio, uint16_t value) {
	if (!audioSkip(0x1C)) {		/* (mGBA sets the GBA's channel 3 volume here, not in GBAudioWriteNR32) */
		audioNote(mTimingGlobalTime(&audio->p->timing), 0x1C, value >> 8);
	}
	__real_GBAAudioWriteSOUND3CNT_HI(audio, value);
}
void __real_GBAAudioWriteWaveRAM(struct GBAAudio* audio, int address, uint32_t value);
void __wrap_GBAAudioWriteWaveRAM(struct GBAAudio* audio, int address, uint32_t value) {
	int i;
	for (i = 0; i < 4; ++i) {
		audioNote(mTimingGlobalTime(&audio->p->timing), 0x30 + address * 4 + i, value >> (8 * i) & 0xFF);
	}
	__real_GBAAudioWriteWaveRAM(audio, address, value);
}

static void quietLog(struct mLogger* logger, int category, enum mLogLevel level, const char* format, va_list args) {
	(void) logger;
	static const char* seen[64];
	static int seenCount[64];
	if (!(level & (mLOG_WARN | mLOG_ERROR | mLOG_FATAL))) {
		return;
	}
	/* print each distinct message format at most 3 times */
	int i;
	for (i = 0; i < 64 && seen[i] && seen[i] != format; ++i);
	if (i < 64) {
		seen[i] = format;
		if (++seenCount[i] > 3) {
			return;
		}
	}
	fprintf(stderr, "[%s] ", mLogCategoryName(category));
	vfprintf(stderr, format, args);
	fputc('\n', stderr);
}
static struct mLogger logger = { .log = quietLog };

#define W 240
#define H 160
static color_t video[W * H];

/* open-addressing PC -> (cycles, count) */
#define HBITS 20
static uint32_t hkey[1 << HBITS];
static uint64_t hcyc[1 << HBITS];
static uint64_t hcnt[1 << HBITS];
static uint8_t hused[1 << HBITS];

static void hadd(uint32_t pc, uint64_t cyc) {
	uint32_t i = (pc * 2654435761u) >> (32 - HBITS);
	while (hused[i] && hkey[i] != pc) {
		i = (i + 1) & ((1 << HBITS) - 1);
	}
	hused[i] = 1;
	hkey[i] = pc;
	hcyc[i] += cyc;
	hcnt[i] += 1;
}

/* Idle = steps taken while the CPU is halted (IntrWait/VBlankIntrWait/HALTCNT). Steps longer than this
 * also count, as before. Halted steps are short when interrupts come every scanline (HBlank IRQs), so
 * the halted flag is what matters. */
#define IDLE_STEP_CYCLES 1000
/* profile: PC under which halted time is recorded */
#define IDLE_PC 0xFFFFFFFEu
static int lastStepHalted;
static uint64_t statTotal, statIdle;
/* lowest SP seen in user/system mode and in IRQ mode while stepping */
static uint32_t minSpUsr = 0xFFFFFFFF, minSpIrq = 0xFFFFFFFF, minSpUsrPc, minSpUsrLr;
static int stepAll;

/* keyplan */
static uint32_t planPc, planAddr;
static int planCount, planNext;
static struct { uint32_t frame, keys; } plan[4096];
/* marks */
static struct { uint32_t pc, addr, word, times; uint64_t step; } marks[8];
static int markCount;
static uint64_t steps;

static uint64_t stepOne(struct mCore* core, struct GBA* gba) {
	uint64_t t0 = mTimingGlobalTime(&gba->timing);
	lastStepHalted = gba->cpu->halted;
	if (planNext < planCount && _ARMPCAddress(gba->cpu) == planPc) {
		uint32_t frame = core->busRead32(core, planAddr);
		while (planNext < planCount && plan[planNext].frame <= frame) {
			core->setKeys(core, plan[planNext++].keys);
		}
	}
	++steps;
	for (int i = 0; i < markCount; ++i) {
		if (_ARMPCAddress(gba->cpu) == marks[i].pc) {
			marks[i].word = core->busRead32(core, marks[i].addr);
			++marks[i].times;
			marks[i].step = steps;
		}
	}
	core->step(core);
	uint32_t sp = gba->cpu->gprs[ARM_SP];
	if (gba->cpu->cpsr.priv == MODE_IRQ) {
		if (sp < minSpIrq) {
			minSpIrq = sp;
		}
	} else if (gba->cpu->cpsr.priv == MODE_SYSTEM || gba->cpu->cpsr.priv == MODE_USER) {
		if (sp < minSpUsr) {
			minSpUsr = sp;
			minSpUsrPc = _ARMPCAddress(gba->cpu);
			minSpUsrLr = gba->cpu->gprs[ARM_LR];
		}
	}
	uint64_t d = mTimingGlobalTime(&gba->timing) - t0;
	statTotal += d;
	if (lastStepHalted || d > IDLE_STEP_CYCLES) {
		statIdle += d;
	}
	return d;
}

static void profile(struct mCore* core, struct GBA* gba, int frames, const char* path) {
	memset(hused, 0, sizeof(hused));
	memset(hcyc, 0, sizeof(hcyc));
	memset(hcnt, 0, sizeof(hcnt));
	uint32_t end = core->frameCounter(core) + frames;
	uint64_t start = mTimingGlobalTime(&gba->timing);
	while (core->frameCounter(core) < end) {
		uint32_t pc = _ARMPCAddress(gba->cpu);
		uint64_t d = stepOne(core, gba);
		hadd(lastStepHalted ? IDLE_PC : pc, d);
	}
	FILE* f = fopen(path, "w");
	for (uint32_t i = 0; i < (1u << HBITS); ++i) {
		if (hused[i]) {
			fprintf(f, "%08x %llu %llu\n", hkey[i], (unsigned long long) hcyc[i], (unsigned long long) hcnt[i]);
		}
	}
	fclose(f);
	printf("%llu\n", (unsigned long long) (mTimingGlobalTime(&gba->timing) - start));
}

/* runlines: a hash of a line of the screen, as gbref's "lines" makes it */
static unsigned long long lineHash(const uint32_t* px, int w) {
	unsigned long long h = 1469598103934665603ULL;
	for (int i = 0; i < w; ++i) {
		h = (h ^ (((px[i] >> 3) & 31) | ((px[i] >> 11) & 31) << 5 | ((px[i] >> 19) & 31) << 10)) * 1099511628211ULL;
	}
	return h;
}

extern int gbaharnessEverDriveTilt;	/* build/mgba-src/src/gba/memory.c (patched) */
static int32_t tilt_x = 0x3A0, tilt_y = 0x3A0;
static int32_t rotReadX(struct mRotationSource* r) { (void) r; return (0x3A0 - tilt_x) * (1 << 22); }
static int32_t rotReadY(struct mRotationSource* r) { (void) r; return (0x3A0 - tilt_y) * (1 << 22); }
static int32_t rotReadZ(struct mRotationSource* r) { (void) r; return 0; }
static struct mRotationSource rotation = { .sample = NULL, .readTiltX = rotReadX, .readTiltY = rotReadY, .readGyroZ = rotReadZ };

int main(int argc, char** argv) {
	if (argc < 2) {
		fprintf(stderr, "usage: %s ROM.gba\n", argv[0]);
		return 1;
	}
	mLogSetDefaultLogger(&logger);
	struct mCore* core = mCoreFind(argv[1]);
	if (!core || !core->init(core)) {
		fprintf(stderr, "cannot create core\n");
		return 1;
	}
	mCoreInitConfig(core, NULL);
	core->setVideoBuffer(core, video, W);
	if (!mCoreLoadFile(core, argv[1])) {
		fprintf(stderr, "cannot load %s\n", argv[1]);
		return 1;
	}
	if (argc > 2 && !mCoreLoadSaveFile(core, argv[2], false)) {
		fprintf(stderr, "cannot open save %s\n", argv[2]);
		return 1;
	}
	struct GBA* gba = core->board;
	audioCore = core;
	if (argc > 3 && atoi(argv[3]) == 64) {
		GBASavedataForceType(&gba->memory.savedata, SAVEDATA_SRAM512);
	}
	core->reset(core);

	static char line[65536];
	setvbuf(stdout, NULL, _IOLBF, 0);
	while (fgets(line, sizeof(line), stdin)) {
		char cmd[32] = { 0 }, arg2[900] = { 0 };
		unsigned long a = 0, b = 0;
		int n = sscanf(line, "%31s %lx %899s", cmd, &a, arg2);
		if (!strcmp(cmd, "frames")) {
			a = strtoul(line + 7, NULL, 10);
			if (stepAll) {
				uint32_t end = core->frameCounter(core) + a;
				while (core->frameCounter(core) < end) {
					stepOne(core, gba);
				}
			} else {
				for (unsigned long i = 0; i < a; ++i) {
					core->runFrame(core);
				}
			}
		} else if (!strcmp(cmd, "cycles")) {
			printf("%llu\n", (unsigned long long) mTimingGlobalTime(&gba->timing));
		} else if (!strcmp(cmd, "frame")) {
			printf("%u\n", core->frameCounter(core));
		} else if (!strcmp(cmd, "keys") && n >= 2) {
			core->setKeys(core, a);
		} else if (!strcmp(cmd, "r") && n >= 3) {
			b = strtoul(arg2, NULL, 0);
			for (unsigned long i = 0; i < b; ++i) {
				printf("%02x", core->busRead8(core, a + i));
			}
			printf("\n");
		} else if (!strcmp(cmd, "w") && n >= 3) {
			for (size_t i = 0; arg2[2 * i] && arg2[2 * i + 1]; ++i) {
				unsigned v;
				sscanf(arg2 + 2 * i, "%2x", &v);
				core->busWrite8(core, a + i, v);
			}
		} else if (!strcmp(cmd, "shot")) {
			char path[900];
			if (sscanf(line, "%*s %899s", path) == 1 && !writePNG(path, (const uint32_t*) video, W, H, W)) {
				printf("error\n");
			}
		} else if (!strcmp(cmd, "profile")) {
			int frames;
			char path[900];
			if (sscanf(line, "%*s %d %899s", &frames, path) == 2) {
				profile(core, gba, frames, path);
			}
		} else if (!strcmp(cmd, "until") && n >= 3) {
			/* optional condition: byte at (gprs[reg] + delta) == val */
			int reg = -1, delta = 0;
			unsigned val = 0;
			sscanf(line, "%*s %*s %*s %d %d %x", &reg, &delta, &val);
			uint32_t end = core->frameCounter(core) + strtoul(arg2, NULL, 0);
			int hit = 0;
			while (core->frameCounter(core) < end) {
				if (_ARMPCAddress(gba->cpu) == a &&
				    (reg < 0 || core->busRead8(core, gba->cpu->gprs[reg & 15] + delta) == val)) {
					hit = 1;
					break;
				}
				stepOne(core, gba);
			}
			printf("%s\n", hit ? "hit" : "timeout");
		} else if (!strcmp(cmd, "step")) {
			unsigned long count = strtoul(line + 5, NULL, 10);
			for (unsigned long i = 0; i < count; ++i) {
				stepOne(core, gba);
			}
		} else if (!strcmp(cmd, "stepframes")) {
			uint32_t end = core->frameCounter(core) + strtoul(line + 11, NULL, 10);
			while (core->frameCounter(core) < end) {
				stepOne(core, gba);
			}
		} else if (!strcmp(cmd, "stats")) {
			printf("%llu %llu\n", (unsigned long long) statTotal, (unsigned long long) statIdle);
			statTotal = statIdle = 0;
		} else if (!strcmp(cmd, "stepall") && n >= 2) {
			stepAll = a != 0;
		} else if (!strcmp(cmd, "stackstats")) {
			printf("%08x %08x %08x %08x\n", minSpUsr, minSpIrq, minSpUsrPc, minSpUsrLr);
			minSpUsr = minSpIrq = 0xFFFFFFFF;
		} else if (!strcmp(cmd, "trace") && n >= 3) {
			/* step until PC == ADDR, then print the last TRACE_LEN instructions before it */
			enum { TRACE_LEN = 64 };
			static uint32_t tr[TRACE_LEN][9];
			unsigned long pos = 0;
			uint32_t end = core->frameCounter(core) + strtoul(arg2, NULL, 10);
			int hit = 0;
			while (core->frameCounter(core) < end) {
				uint32_t pc = _ARMPCAddress(gba->cpu);
				if (pc == a) {
					hit = 1;
					break;
				}
				uint32_t* e = tr[pos++ % TRACE_LEN];
				e[0] = pc;
				e[1] = gba->cpu->cpsr.packed;
				for (int i = 0; i < 4; ++i) {
					e[2 + i] = gba->cpu->gprs[i];
				}
				e[6] = gba->cpu->gprs[9];
				e[7] = gba->cpu->gprs[ARM_SP];
				e[8] = gba->cpu->gprs[ARM_LR];
				stepOne(core, gba);
			}
			for (unsigned long i = pos > TRACE_LEN ? pos - TRACE_LEN : 0; i < pos; ++i) {
				uint32_t* e = tr[i % TRACE_LEN];
				printf("pc=%08x cpsr=%08x r0=%08x r1=%08x r2=%08x r3=%08x r9=%08x sp=%08x lr=%08x\n",
				       e[0], e[1], e[2], e[3], e[4], e[5], e[6], e[7], e[8]);
			}
			printf(hit ? "hit\n" : "timeout\n");
		} else if (!strcmp(cmd, "watch") && n >= 3) {
			/* watch ADDR LEN MAXFRAMES: step until any of LEN bytes at ADDR changes, then print the
			 * PC of the instruction that changed it and the registers before it ran */
			unsigned long len = 0, maxf = 0;
			sscanf(line, "%*s %*lx %lu %lu", &len, &maxf);
			if (len > 256) {
				len = 256;
			}
			uint8_t before[256];
			for (unsigned long i = 0; i < len; ++i) {
				before[i] = core->rawRead8(core, a + i, -1);
			}
			uint32_t end = core->frameCounter(core) + maxf;
			int hit = 0;
			while (!hit && core->frameCounter(core) < end) {
				uint32_t pc = _ARMPCAddress(gba->cpu);
				uint32_t r[16];
				memcpy(r, gba->cpu->gprs, sizeof(r));
				stepOne(core, gba);
				for (unsigned long i = 0; i < len; ++i) {
					uint8_t v = core->rawRead8(core, a + i, -1);
					if (v != before[i]) {
						printf("pc=%08x offset=%lu %02x->%02x", pc, i, before[i], v);
						for (int k = 0; k < 16; ++k) {
							printf(" r%d=%08x", k, r[k]);
						}
						printf("\n");
						hit = 1;
						break;
					}
				}
			}
			printf(hit ? "hit\n" : "timeout\n");
		} else if (!strcmp(cmd, "dma")) {
			/* per channel: control, source and destination of the next transfer */
			for (int i = 0; i < 4; ++i) {
				struct GBADMA* d = &gba->memory.dma[i];
				printf("%04x %08x %08x%c", d->reg, d->nextSource, d->nextDest, i == 3 ? '\n' : ' ');
			}
		} else if ((!strcmp(cmd, "ssave") || !strcmp(cmd, "sload")) && n >= 2 && a < 16) {
			static void* slots[16];
			if (!slots[a]) {
				slots[a] = malloc(core->stateSize(core));
			}
			if (cmd[1] == 's' ? !core->saveState(core, slots[a]) : !core->loadState(core, slots[a])) {
				printf("error state\n");
			}
		} else if (!strcmp(cmd, "gbtrace") && n >= 3) {
			/* gbtrace MAXFRAMES PATH GLOBALPTR: step MAXFRAMES video frames and append one line per GB
			 * instruction Satoru dispatches ("ldr pc,[r10,r0,lsl#2]" taken) to PATH:
			 * "gbpc bank a f bc de hl sp" (hex; bank = ROM bank at $4000-$7FFF, from memmap_tbl at
			 * GLOBALPTR+1088). For comparison with gbref pclog. */
			char path[512];
			unsigned long gp = 0;
			if (sscanf(line, "%*s %*s %511s %lx", path, &gp) < 2) {
				printf("usage\n");
			} else {
				FILE* f = fopen(path, "a");
				uint32_t end = core->frameCounter(core) + a;
				uint32_t romstart = 0;
				static uint32_t tbl[256];
				uint32_t tblframe = 0xFFFFFFFF, lastnpc = 0;
				unsigned long cnt = 0;
				while (core->frameCounter(core) < end) {
					uint32_t pc = _ARMPCAddress(gba->cpu);
					(void) pc;
					stepOne(core, gba);
					uint32_t npc = _ARMPCAddress(gba->cpu);
					if (core->frameCounter(core) != tblframe) {	/* opcode handlers: table at GLOBALPTR */
						tblframe = core->frameCounter(core);
						for (int k = 0; k < 256; ++k) {
							tbl[k] = core->rawRead32(core, gp + k * 4, -1) & ~1u;
						}
					}
					int disp = 0;
					if (npc != lastnpc) {
						for (int k = 0; k < 256; ++k) {
							if (tbl[k] == npc) {
								disp = 1;
								break;
							}
						}
					}
					lastnpc = npc;
					uint32_t r9 = gba->cpu->gprs[9];
					uint32_t r[12];
					memcpy(r, gba->cpu->gprs, sizeof(r));
					if (disp && f) {
						uint32_t gpc = r9 - 1, addr = 0xFFFFFFFF, bank = 0;
						for (int pg = 0; pg < 16; ++pg) {
							uint32_t b = core->rawRead32(core, gp + 1088 + pg * 4, -1);
							uint32_t x = gpc - b;
							if (x >= (uint32_t) pg * 0x1000 && x < (uint32_t) (pg + 1) * 0x1000) {
								addr = x;
								break;
							}
						}
						uint32_t b4 = core->rawRead32(core, gp + 1088 + 4 * 4, -1);
						(void) romstart;
						bank = b4;
						fprintf(f, "%04x %08x %02x %02x %04x %04x %04x %04x %u %u\n", addr & 0xFFFF, bank, r[4] >> 24,
						        r[3] >> 24, r[5] >> 16, r[6] >> 16, r[7] >> 16, r[11] >> 16,
						        core->rawRead32(core, gp + 1204, -1), core->rawRead8(core, gp + 0x4e8, -1));
						++cnt;
					}
				}
				if (f) {
					fclose(f);
				}
				printf("%lu\n", cnt);
			}
		} else if (!strcmp(cmd, "regs")) {
			for (int i = 0; i < 16; ++i) {
				printf("%08x ", gba->cpu->gprs[i]);
			}
			printf("%08x\n", gba->cpu->cpsr.packed);
		} else if (!strcmp(cmd, "tilt")) {
			unsigned x, y;
			if (sscanf(line, "%*s %x %x", &x, &y) == 2) {
				tilt_x = x & 0xFFF;
				tilt_y = y & 0xFFF;
				if (!gbaharnessEverDriveTilt) {
					gbaharnessEverDriveTilt = 1;
					GBAHardwareInitTilt(&gba->memory.hw);
					core->setPeripheral(core, mPERIPH_ROTATION, &rotation);
				}
				printf("ok\n");
			} else {
				printf("error tilt X Y\n");
			}
		} else if (!strcmp(cmd, "keyplan")) {
			int at = 0;
			planCount = planNext = 0;
			if (sscanf(line, "%*s %x %x %n", &planPc, &planAddr, &at) >= 2) {
				for (char* q = strtok(line + at, ",\n"); q && planCount < 4096; q = strtok(NULL, ",\n")) {
					if (sscanf(q, "%u:%x", &plan[planCount].frame, &plan[planCount].keys) == 2) {
						++planCount;
					}
				}
			}
			printf("%d\n", planCount);
		} else if (!strcmp(cmd, "marks")) {
			char* q = line + 5;
			int used;
			memset(marks, 0, sizeof(marks));
			markCount = 0;
			while (markCount < 8 && sscanf(q, " %x %x%n", &marks[markCount].pc, &marks[markCount].addr, &used) == 2) {
				++markCount;
				q += used;
			}
			printf("%d\n", markCount);
		} else if (!strcmp(cmd, "noobj")) { gba->video.renderer->disableOBJ = true;
		} else if (!strcmp(cmd, "runlines")) {
			unsigned until, addr, max;
			int x, y, w, h;
			if (sscanf(line, "%*s %u %x %u %d %d %d %d", &until, &addr, &max, &x, &y, &w, &h) != 7 ||
			    x < 0 || y < 0 || w < 1 || h < 0 || x + w > W || y + h > H) {
				printf("error runlines\n");
			} else {
				while (max-- && core->busRead32(core, addr) < until) {
					uint32_t end = core->frameCounter(core) + 1;
					while (core->frameCounter(core) < end) {
						stepOne(core, gba);
					}
					{ static FILE* f_; static uint16_t o_[240 * 160]; const char* p_ = getenv("FIGD"); if (p_ && !f_) f_ = fopen(p_, "ab"); if (f_ && h == 1) { for (int j = 0; j < 240 * 160; ++j) { uint32_t p = ((const uint32_t*) video)[j]; o_[j] = ((p >> 3) & 31) | ((p >> 11) & 31) << 5 | ((p >> 19) & 31) << 10; } fwrite(o_, 2, 240 * 160, f_); fflush(f_); } }
					printf("%u", core->busRead32(core, addr));
					if (getenv("FIG")) {
						int c = 0; unsigned d = core->busRead16(core, 0x04000000);
						static const int W_[3][4] = {{8,16,32,64},{16,32,32,64},{8,8,16,32}}, H_[3][4] = {{8,16,32,64},{8,8,16,32},{16,32,32,64}};
						if ((d & 0x1000) && !(d & 0x80)) for (int j = 0; j < 128; ++j) {
							unsigned a0 = core->busRead16(core, 0x07000000 + j * 8), a1 = core->busRead16(core, 0x07000002 + j * 8); int sh = a0 >> 14, sz = a1 >> 14;
							if (((a0 >> 8) & 3) == 2 || sh == 3) continue;
							int yy = a0 & 255, xx = a1 & 511; if (yy >= 160) yy -= 256; if (xx >= 240) xx -= 512;
							if (yy < 152 && yy + H_[sh][sz] > 8 && xx < 200 && xx + W_[sh][sz] > 40) ++c;
						}
						printf(" %d", c);
					}
					for (int j = 0; j < markCount; ++j) {
						printf(" %u:%u:%llu", marks[j].word, marks[j].times, (unsigned long long) marks[j].step);
					}
					for (int j = 0; j < h; ++j) {
						printf(" %016llx", lineHash((const uint32_t*) video + (y + j) * W + x, w));
					}
					printf("\n");
				}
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
