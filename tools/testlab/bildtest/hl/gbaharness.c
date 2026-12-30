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
 *   stackstats          lowest SP in user/system mode in IWRAM, lowest SP in IRQ mode, PC/LR at the lowest
 *                       user SP, the lowest user SP in EWRAM, the lowest one in IWRAM outside of interrupts,
 *                       its PC/LR, and how many bytes interrupts went below the SP they came at, while stepping;
 *                       resets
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
#include "zeilenhash.h"
#include "bildspeicher.h"
#include "eigen.h"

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
/* mGBA keeps a DMA's count of words to go (nextCount) when the channel is switched off in the 3 cycles between its
 * HBlank and its first word: switched on again, it never starts any more (GBADMARunHblank takes only channels without one).
 * The hardware has nothing to go then. Seen with the full screen's per-line palettes (WCW Mayhem) */
uint16_t __real_GBADMAWriteCNT_HI(struct GBA* gba, int dma, uint16_t control);
uint16_t __wrap_GBADMAWriteCNT_HI(struct GBA* gba, int dma, uint16_t control) {
	uint16_t r = __real_GBADMAWriteCNT_HI(gba, dma, control);
	if (!GBADMARegisterIsEnable(gba->memory.dma[dma].reg)) gba->memory.dma[dma].nextCount = 0;
	return r;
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
static uint32_t minSpUsr = 0xFFFFFFFF, minSpIrq = 0xFFFFFFFF, minSpEwram = 0xFFFFFFFF, minSpUsrPc, minSpUsrLr;
/* the same for the program and its interrupts apart: together they need the sum of both, however rarely an interrupt
 * comes at the deepest moment */
static uint32_t minSpMain = 0xFFFFFFFF, minSpMainPc, minSpMainLr, maxIrqDepth;
static int stepAll;

static void mainStack(struct ARMCore* cpu, uint32_t sp) {
	static uint32_t lastSp, irqSp, irqPc;
	static int inIrq;
	uint32_t pc = _ARMPCAddress(cpu);
	if (cpu->cpsr.priv == MODE_IRQ) {
		if (!inIrq && pc < 0x4000) {	/* the BIOS's vector (not crt0 setting that mode's SP) */
			inIrq = 1;
			irqSp = lastSp;
			irqPc = cpu->gprs[ARM_LR] - 4;
		}
		return;
	}
	if (cpu->cpsr.priv != MODE_SYSTEM && cpu->cpsr.priv != MODE_USER) {
		return;
	}
	if (inIrq && sp == irqSp && pc - (irqPc - 8) <= 16) {
		inIrq = 0;			/* back where it came */
	}
	if (inIrq) {
		if (sp < irqSp && irqSp - sp < 0x1000 && irqSp - sp > maxIrqDepth) {
			maxIrqDepth = irqSp - sp;
		}
		return;
	}
	lastSp = sp;
	if (sp >= 0x03000000 && sp < minSpMain) {
		minSpMain = sp;
		minSpMainPc = pc;
		minSpMainLr = cpu->gprs[ARM_LR];
	}
}

static uint64_t stepOne(struct mCore* core, struct GBA* gba) {
	uint64_t t0 = mTimingGlobalTime(&gba->timing);
	lastStepHalted = gba->cpu->halted;
	core->step(core);
	uint32_t sp = gba->cpu->gprs[ARM_SP];
	mainStack(gba->cpu, sp);
	if (gba->cpu->cpsr.priv == MODE_IRQ) {
		if (sp < minSpIrq) {
			minSpIrq = sp;
		}
	} else if (gba->cpu->cpsr.priv == MODE_SYSTEM || gba->cpu->cpsr.priv == MODE_USER) {
		if (sp < 0x03000000) {		/* sram.c list_change and chain_repair have theirs in EWRAM */
			if (sp < minSpEwram) {
				minSpEwram = sp;
			}
		} else if (sp < minSpUsr) {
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

static inline void stepLean(struct mCore* core, struct GBA* gba) {
	uint64_t t0 = mTimingGlobalTime(&gba->timing); int h = gba->cpu->halted;
	core->step(core);
	uint64_t d = mTimingGlobalTime(&gba->timing) - t0;
	if (h || d > IDLE_STEP_CYCLES) statIdle += d;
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

#ifdef OHNE_TILT
static int gbaharnessEverDriveTilt;	/* (a libmgba without the patch: no tilt sensor) */
#else
extern int gbaharnessEverDriveTilt;	/* build/mgba-src/src/gba/memory.c (patched) */
#endif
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

	static char line[8192];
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
		} else if (!strcmp(cmd, "spur")) {	/* ADDR(GB-Bild) ADDR(line144) VON BIS TASTEN AUS HALT.. - ADDR:LEN.. : Lauf mit Tasten an Zeile 144; ab VON an jedem HALT: Takte, GB-Bild, Nummer des Halts, VCOUNT, Speicher (hex) */
			unsigned long adr, L, von, bis; char tas[400], path[400]; int off = 0;
			if (sscanf(line, "%*s %lx %lx %lu %lu %399s %399s%n", &adr, &L, &von, &bis, tas, path, &off) == 6) {
				static unsigned long tf[4000], tk[4000], ha[32], ma[32], ml[32]; int tn = 0, ti = 0, hn = 0, mn = 0; FILE* t = fopen(tas, "r"); char* p = strtok(line + off, " \n");
				while (t && tn < 4000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				for (; p && strcmp(p, "-") && hn < 32; p = strtok(NULL, " \n")) ha[hn++] = strtoul(p, NULL, 16);
				for (p = strtok(NULL, " \n"); p && mn < 32; p = strtok(NULL, " \n")) if (sscanf(p, "%lx:%lu", &ma[mn], &ml[mn]) == 2) ++mn;
				FILE* f = fopen(path, "w"); uint32_t g, ende = core->frameCounter(core) + 60000;
				while ((g = core->busRead32(core, adr)) <= bis && core->frameCounter(core) < ende) {
					int nah = ti < tn && g + 2 >= tf[ti];
					if (g + 1 < von && !nah) { core->runFrame(core); continue; }
					uint32_t pc = _ARMPCAddress(gba->cpu);
					if (nah && pc == L && g >= tf[ti]) core->setKeys(core, tk[ti++]);
					static int vz = -1; int vn = core->busRead16(core, 0x4000006); int neu = vn != vz; vz = vn;	/* HALT 1: jede neue GBA-Zeile */
					if (g >= von) for (int i = 0; i < hn; ++i) if (pc == ha[i] || (ha[i] == 1 && neu)) {
						fprintf(f, "%llu %u %d %u", (unsigned long long) mTimingGlobalTime(&gba->timing), g, i, core->busRead16(core, 0x4000006));
						for (int j = 0; j < mn; ++j) { fputc(' ', f); if (ma[j] >= 2 && ma[j] < 6) { fprintf(f, "%08x", (unsigned) gba->memory.dma[ma[j] - 2].nextCount); continue; }	/* ADDR 2-5: nextCount der DMA 0-3 (mGBA) */
							for (unsigned long q = 0; q < ml[j]; ++q) fprintf(f, "%02x", core->busRead8(core, ma[j] + q)); }
						fputc('\n', f);
					}
					stepOne(core, gba);
				}
				fclose(f); printf("%d Tasten %d\n", hn, ti);
			}
		} else if (!strcmp(cmd, "klemmt")) {	/* ADDR(GB-Bild) ADDR(line144) VON BIS TASTEN AUS : jede Stelle, an der ein DMA-Kanal mit HBlank abgeschaltet wird, waehrend mGBA ihn schon angestossen hat */
			unsigned long adr, L, von, bis; char tas[400], path[400];
			if (sscanf(line, "%*s %lx %lx %lu %lu %399s %399s", &adr, &L, &von, &bis, tas, path) == 6) {
				static unsigned long tf[4000], tk[4000]; int tn = 0, ti = 0; FILE* t = fopen(tas, "r");
				while (t && tn < 4000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				FILE* f = fopen(path, "w"); uint32_t g, ende = core->frameCounter(core) + 60000; int an[4] = { 0 };
				while ((g = core->busRead32(core, adr)) <= bis && core->frameCounter(core) < ende) {
					int nah = ti < tn && g + 2 >= tf[ti];
					if (g + 1 < von && !nah) { core->runFrame(core); continue; }
					uint32_t pc = _ARMPCAddress(gba->cpu);
					if (nah && pc == L && g >= tf[ti]) core->setKeys(core, tk[ti++]);
					stepOne(core, gba);
					for (int i = 0; i < 4; ++i) {
						struct GBADMA* d = &gba->memory.dma[i]; int e = !GBADMARegisterIsEnable(d->reg) && d->nextCount;
						if (e && !an[i]) fprintf(f, "%u %u %d %u %08x %08x %08x %d\n", g, core->frameCounter(core), i, core->busRead16(core, 0x4000006), pc, d->reg, (unsigned) d->nextCount, (int) (d->when - mTimingCurrentTime(&gba->timing)));
						an[i] = e;
					}
				}
				fclose(f); printf("Tasten %d\n", ti);
			}
		} else if (!strcmp(cmd, "farben")) {	/* ADDR(GB-Bild) ADDR(line144) VON BIS TASTEN AUS NSHOW PALS : Vollbild, GBC: GBA-Bilder mit einem Farbsatz (NSHOW < 2), deren BG-Farben nicht die zuletzt gezeigten (FS_PALS) sind */
			unsigned long adr, L, von, bis, ns, ps; char tas[400], path[400];
			if (sscanf(line, "%*s %lx %lx %lu %lu %399s %399s %lx %lx", &adr, &L, &von, &bis, tas, path, &ns, &ps) == 8) {
				static unsigned long tf[4000], tk[4000]; int tn = 0, ti = 0, z = 0, lang = 0, zahl = 0; uint32_t g0 = 0; FILE* t = fopen(tas, "r");
				while (t && tn < 4000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				FILE* f = fopen(path, "w"); uint32_t g;
				while ((g = core->busRead32(core, adr)) < bis && ++z < 60000) {
					uint32_t fc = core->frameCounter(core);
					while (core->frameCounter(core) == fc) {
						if (ti < tn && core->busRead32(core, adr) + 2 >= tf[ti]) {
							if (_ARMPCAddress(gba->cpu) == L && core->busRead32(core, adr) >= tf[ti]) { stepOne(core, gba); core->setKeys(core, tk[ti++]); }
							else stepOne(core, gba);
						} else {
							core->runFrame(core); break;
						}
					}
					if (g < von) continue;
					++zahl; int n = 0;
					if (core->busRead32(core, ns) < 2 && !(core->busRead16(core, 0x4000000) & 0x80)) for (int i = 0; i < 64; i += 2) n += core->busRead16(core, 0x5000100 + i) != core->busRead16(core, ps + i);
					uint32_t nsh = core->busRead32(core, ns);	/* Zeilenfarben: am Bildende muss die letzte Reihe im Farbspeicher stehen, sonst waren sie verrutscht oder fehlten */
					if (nsh >= 2 && !(nsh & 0x80000000) && !(core->busRead16(core, 0x4000000) & 0x80)) {
						uint32_t lp = core->busRead32(core, ns + 16), ln = core->busRead32(core, lp + 68), lo = core->busRead32(core, lp + 72), ls = core->busRead32(core, lp + 76); int m = 0;
						if (ln >= 1 && ln <= 160 && lo < 64 && ls >= 8 && ls <= 64) for (uint32_t i = 0; i < ls; i += 2) m += core->busRead16(core, 0x5000100 + lo + i) != core->busRead16(core, lp + 80 + (ln - 1) * ls + i);
						if (m) fprintf(f, "R %u\n", g);
					}
					if (n) { if (!lang) g0 = g; ++lang; }
					else if (lang) { fprintf(f, "%u %d\n", g0, lang); lang = 0; }
				}
				if (lang) fprintf(f, "%u %d\n", g0, lang);
				fprintf(f, "Z %d\n", zahl); fclose(f); printf("%d\n", z);
			}
		} else if (!strcmp(cmd, "eigen")) {	/* OUT VON NAME=ADDR .. : eigen.h. Before bild, which ends it */
			printf("%d\n", eigenAn(core, gba, line + 5));
		} else if (!strcmp(cmd, "bild")) {	/* ADDR(GB frame) ADDR(line144) VON BIS VOLL KEYS OUT : as lauf, but the pictures themselves (bildspeicher.h), a GBA frame each. VOLL 1: the full screen, one point for every GB point */
			unsigned long adr, L, von, bis; int voll = 0; char tas[400], out[400];
			if (sscanf(line, "%*s %lx %lx %lu %lu %d %399s %399s", &adr, &L, &von, &bis, &voll, tas, out) == 7) {
				static unsigned long tf[6000], tk[6000]; int tn = 0, ti = 0, z = 0; FILE* t = fopen(tas, "r"); uint32_t alt = 0; int steht = 0;
				while (t && tn < 6000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				struct Bilder* b = bilderAuf(out); static uint16_t px[160 * 144];
				while (core->busRead32(core, adr) < bis && ++z < 60000) {
					uint32_t fc = core->frameCounter(core);
					while (core->frameCounter(core) == fc) {
						if (ti < tn && core->busRead32(core, adr) + 2 >= tf[ti]) {
							if (_ARMPCAddress(gba->cpu) == L && core->busRead32(core, adr) >= tf[ti]) { stepOne(core, gba); core->setKeys(core, tk[ti++]); }
							else stepOne(core, gba);
						} else {
							core->runFrame(core); break;
						}
					}
					uint32_t g = core->busRead32(core, adr);
					steht = g == alt ? steht + 1 : 0; alt = g; if (steht > 600) break;	/* (it hangs) */
					if (g < von) continue;
					const uint32_t* v = (const uint32_t*) video;
					if (voll) for (int y = 0; y < 144; ++y) for (int x = 0; x < 160; ++x) px[y * 160 + x] = bild15(v[(y * 256 + 230) / 231 * W + (x * 256 + 170) / 171]);
					else for (int y = 0; y < 144; ++y) for (int x = 0; x < 160; ++x) px[y * 160 + x] = bild15(v[(y + 8) * W + x + 40]);
					bildDazu(b, g, px);
				}
				bilderZu(b); eigenZu(); printf("%d %u\n", z, (unsigned) core->busRead32(core, adr));
			}
		} else if (!strcmp(cmd, "zustand")) {	/* ADDR(GB frame) ADDR(line144) KEYS OUT F,F,.. ADDR:LEN .. : with the keys to line 144 of the GB frames F: the memory there. An ADDR with * is a pointer. OUT: u32 frame and the bytes, a record each */
			unsigned long adr, L; char tas[400], out[400], fl[900]; int off = 0;
			if (sscanf(line, "%*s %lx %lx %399s %399s %899s%n", &adr, &L, tas, out, fl, &off) == 5) {
				static unsigned long tf[6000], tk[6000]; int tn = 0, ti = 0, z = 0; FILE* t = fopen(tas, "r"); FILE* o = fopen(out, "wb");
				while (t && tn < 6000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				for (char* e = strtok(fl, ","); e; e = strtok(NULL, ",")) {
					unsigned long ziel = strtoul(e, NULL, 10);
					while (++z < 400000000) {
						uint32_t g = core->busRead32(core, adr); int hier = _ARMPCAddress(gba->cpu) == L;
						if (ti < tn && hier && g >= tf[ti]) core->setKeys(core, tk[ti++]);
						if (hier && g >= ziel) break;
						if (g + 3 < ziel && !(ti < tn && g + 2 >= tf[ti])) { core->runFrame(core); z += 100000; } else stepOne(core, gba);
					}
					uint32_t g = core->busRead32(core, adr); fwrite(&g, 4, 1, o);
					char* q = line + off; char wort[80]; int m = 0;
					while (sscanf(q, "%79s%n", wort, &m) == 1) {
						q += m; int zeig = wort[0] == '*'; char* c = strchr(wort, ':'); uint32_t a = strtoul(wort + zeig, NULL, 16); unsigned long n = c ? strtoul(c + 1, NULL, 10) : 0;
						if (zeig) a = core->busRead32(core, a);
						for (unsigned long i = 0; i < n; ++i) fputc(core->busRead8(core, a + i), o);
					}
				}
				fclose(o);
			}
		} else if (!strcmp(cmd, "lauf")) {	/* ADDR(GB-Bild) ADDR(line144) VON BIS VOLL TASTEN AUS : ganzer Lauf, Tasten an Zeile 144, ab VON je GBA-Bild eine Zeile */
			unsigned long adr, L, von, bis; int voll = 0; char tas[400], path[400];
			if (sscanf(line, "%*s %lx %lx %lu %lu %d %399s %399s", &adr, &L, &von, &bis, &voll, tas, path) == 7) {
				static unsigned long tf[4000], tk[4000]; int tn = 0, ti = 0, z = 0; FILE* t = fopen(tas, "r");
				while (t && tn < 4000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				FILE* f = fopen(path, "wb"); static uint32_t kl[160 * 144];
				FILE* raw = NULL; if (voll & 16) { char p2[420]; sprintf(p2, "%s.raw", path); raw = fopen(p2, "wb"); voll &= 15; }
				while (core->busRead32(core, adr) < bis && ++z < 60000) {
					uint32_t fc = core->frameCounter(core);
					while (core->frameCounter(core) == fc) {
						if (ti < tn && core->busRead32(core, adr) + 2 >= tf[ti]) {
							if (_ARMPCAddress(gba->cpu) == L && core->busRead32(core, adr) >= tf[ti]) { stepOne(core, gba); core->setKeys(core, tk[ti++]); }
							else stepOne(core, gba);
						} else {
							core->runFrame(core); break;
						}
					}
					uint32_t g = core->busRead32(core, adr);
					if (g < von) continue;
					if (raw) {
						static uint16_t r5[160 * 144];
						for (int y = 0; y < 144; ++y) for (int x = 0; x < 160; ++x) {
							uint32_t c = voll ? ((uint32_t*) video)[(y * 256 + 230) / 231 * W + (x * 256 + 170) / 171] : ((uint32_t*) video)[(y + 8) * W + x + 40];
							r5[y * 160 + x] = (c >> 3 & 31) << 10 | (c >> 11 & 31) << 5 | (c >> 19 & 31);
						}
						fwrite(r5, 2, 160 * 144, raw);
					}
					if (voll) {
						for (int y = 0; y < 144; ++y) for (int x = 0; x < 160; ++x) kl[y * 160 + x] = ((uint32_t*) video)[(y * 256 + 230) / 231 * W + (x * 256 + 170) / 171];
						zeilenhash(f, g, kl, 160, 160, 144);
					} else zeilenhash(f, g, (const uint32_t*) video + 8 * W + 40, W, 160, 144);
				}
				if (raw) fclose(raw);
				fclose(f); printf("%d\n", z);
			}
		} else if (!strcmp(cmd, "last")) {	/* ADDR(GB-Bild) ADDR(line144) TASTEN VON1 BIS1 VON2 BIS2.. : Takte gesamt und Leerlauf, GB- und GBA-Bilder je Abschnitt, von line144 zu line144 */
			unsigned long adr, L; char tas[400]; int off = 0;
			if (sscanf(line, "%*s %lx %lx %399s%n", &adr, &L, tas, &off) == 3) {
				static unsigned long tf[4000], tk[4000]; int tn = 0, ti = 0; FILE* t = fopen(tas, "r"); char* p = line + off; unsigned long von, bis; int m = 0;
				while (t && tn < 4000 && fscanf(t, "%lu %lx", &tf[tn], &tk[tn]) == 2) ++tn;
				if (t) fclose(t);
				while (sscanf(p, "%lu %lu%n", &von, &bis, &m) == 2) {
					p += m; int z = 0;
					uint64_t c0 = 0, i0 = 0; uint32_t g0 = 0, f0 = 0; int an = 0;
					while (++z < 400000000) {
						uint32_t g = core->busRead32(core, adr); int amL = _ARMPCAddress(gba->cpu) == L;
						if (ti < tn && amL && g >= tf[ti]) { core->setKeys(core, tk[ti++]); }
						if (!an && amL && g >= von) { an = 1; c0 = mTimingGlobalTime(&gba->timing); i0 = statIdle; g0 = g; f0 = core->frameCounter(core); }
						else if (an && amL && g >= bis) { printf("%llu %llu %u %u\n", (unsigned long long) (mTimingGlobalTime(&gba->timing) - c0), (unsigned long long) (statIdle - i0), g - g0, core->frameCounter(core) - f0); break; }
						if (!an && g + 3 < von && !(ti < tn && g + 2 >= tf[ti])) { core->runFrame(core); z += 100000; }
						else stepLean(core, gba);
					}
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
		} else if (!strcmp(cmd, "ereig")) {	/* ereig N PFAD WORT PC PC .. : N Bilder; je Treffer eines PC: Bild, VCOUNT, PC, das Wort an der Adresse WORT, r0-r3, lr */
			int frames = 0, off = 0, k = 0;
			uint32_t word = 0, pcs[24];
			char path[900];
			if (sscanf(line, "%*s %d %899s %x%n", &frames, path, &word, &off) == 3) {
				char* q = line + off;
				while (k < 24) {
					char* e;
					uint32_t v = strtoul(q, &e, 16);
					if (e == q) {
						break;
					}
					pcs[k++] = v;
					q = e;
				}
				FILE* f = fopen(path, "a");
				uint32_t end = core->frameCounter(core) + frames;
				while (f && core->frameCounter(core) < end) {
					uint32_t pc = _ARMPCAddress(gba->cpu);
					for (int i = 0; i < k; ++i) {
						if (pcs[i] == pc) {
							fprintf(f, "%u %u %08x %u %x %x %x %x %x %x %x\n", (unsigned) core->frameCounter(core), (unsigned) gba->video.vcount, (unsigned) pc,
								(unsigned) core->busRead32(core, word), (unsigned) gba->cpu->gprs[0], (unsigned) gba->cpu->gprs[1], (unsigned) gba->cpu->gprs[2],
								(unsigned) gba->cpu->gprs[3], (unsigned) gba->cpu->gprs[14], (unsigned) gba->cpu->gprs[8], (unsigned) gba->cpu->gprs[9]);
							break;
						}
					}
					stepOne(core, gba);
				}
				if (f) {
					fclose(f);
				}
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
			printf("%08x %08x %08x %08x %08x %08x %08x %08x %08x\n", minSpUsr, minSpIrq, minSpUsrPc, minSpUsrLr, minSpEwram,
				minSpMain, minSpMainPc, minSpMainLr, maxIrqDepth);
			minSpUsr = minSpIrq = minSpEwram = minSpMain = 0xFFFFFFFF;
			maxIrqDepth = 0;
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
						fprintf(f, "%04x %08x %02x %02x %04x %04x %04x %04x %u %u %d\n", addr & 0xFFFF, bank, r[4] >> 24,
						        r[3] >> 24, r[5] >> 16, r[6] >> 16, r[7] >> 16, r[11] >> 16,
						        core->rawRead32(core, gp + 1204, -1), core->rawRead8(core, gp + 0x4e8, -1), (int32_t) r[8] >> 4);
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
