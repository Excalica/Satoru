/* Makes the sound of an audiolog.h file, with mGBA's own model of the GB's sound channels.
 * usage: apurender LOG OUT.wav START SECONDS [gb|gba] [ideal|hw|res=N] [ch=12345]
 *   START, SECONDS   the part to make (seconds of the log's time)
 *   gb, gba          whose channels: envelopes and wave RAM (two banks) differ
 *   ideal            the channels' sum as it is, 1048576 times a second: a perfect output stage
 *   hw               as the GBA puts it out: sampled and held at 32768 << N Hz and cut to 9 - N bits, N the
 *                    resolution in SOUNDBIAS (bits 14-15) as the log sets it. res=N: always N
 *   ch=              only these channels (5: Direct Sound A)
 * 48 kHz, 16 bits, stereo, low-passed at 20 kHz and high-passed at 30 Hz as the console's output is.
 * The level is the same for all: two outputs can be subtracted.
 *
 * Each channel swings +/- around the middle on the GBA (GBATEK: +/-$80 of $400 each at full volume), so four
 * loud ones just fit; mGBA itself has them on one side of the middle and clips there. That the GBA cuts to 9 - N
 * bits is GBATEK's word ("amplitude resolution"); mGBA only samples faster. */
#include <mgba/core/timing.h>
#include <mgba/internal/gb/audio.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct AudioWrite { uint64_t time; uint32_t frame; uint8_t reg, val; uint16_t zero; };
#define STEP 16			/* one step of the simulation: 1048576 Hz */
#define SEQ (16777216 / 512)	/* the frame sequencer */
#define TAPS (24 * 22)
#define PHASES 64
static float fir[PHASES][2 * TAPS];

static struct mTiming timing;
static int32_t relative, nextEvent;
static uint8_t nr52;
static struct GBAudio a;
static int gba, res = 3, cnth, fifo;

static void write1(int r, int v) {
	switch (r) {
	case 0x10: GBAudioWriteNR10(&a, v); break;
	case 0x11: GBAudioWriteNR11(&a, v); break;
	case 0x12: GBAudioWriteNR12(&a, v); break;
	case 0x13: GBAudioWriteNR13(&a, v); break;
	case 0x14: GBAudioWriteNR14(&a, v); break;
	case 0x16: GBAudioWriteNR21(&a, v); break;
	case 0x17: GBAudioWriteNR22(&a, v); break;
	case 0x18: GBAudioWriteNR23(&a, v); break;
	case 0x19: GBAudioWriteNR24(&a, v); break;
	case 0x1A:
		if (gba) {
			a.ch3.size = v >> 5 & 1;
			a.ch3.bank = v >> 6 & 1;
		}
		GBAudioWriteNR30(&a, v);
		break;
	case 0x1B: GBAudioWriteNR31(&a, v); break;
	case 0x1C:
		GBAudioWriteNR32(&a, v);
		if (gba) {
			a.ch3.volume = v >> 5;	/* (bit 7: 75 %) */
		}
		break;
	case 0x1D: GBAudioWriteNR33(&a, v); break;
	case 0x1E: GBAudioWriteNR34(&a, v); break;
	case 0x20: GBAudioWriteNR41(&a, v); break;
	case 0x21: GBAudioWriteNR42(&a, v); break;
	case 0x22: GBAudioWriteNR43(&a, v); break;
	case 0x23: GBAudioWriteNR44(&a, v); break;
	case 0x24: GBAudioWriteNR50(&a, v); break;
	case 0x25: GBAudioWriteNR51(&a, v); break;
	case 0x26:
		if (gba && !(v & 0x80)) {
			a.ch3.size = a.ch3.bank = 0;	/* (SOUND3CNT_L is 0 with the sound off) */
		}
		GBAudioWriteNR52(&a, v);
		break;
	case 0x89: res = v >> 6; break;
	case 0x82: cnth = (cnth & 0xFF00) | v; break;
	case 0x83: cnth = (cnth & 0xFF) | v << 8; break;
	case 0xA0: fifo = (int8_t) v; break;
	}
	if (r >= 0x30 && r < 0x40) {
		GBAudioRun(&a, mTimingCurrentTime(&timing), 4);
		if (gba) {
			int bank = a.enable ? !a.ch3.bank : 1;	/* the CPU has the bank that does not play */
			((uint8_t*) a.ch3.wavedata32)[bank * 16 + r - 0x30] = v;
		} else if (!a.playingCh3) {
			a.ch3.wavedata8[r - 0x30] = v;
		} else {
			a.ch3.wavedata8[a.ch3.window >> 1] = v;
		}
	}
}

/* the four channels' values now, doubled: -15..15 */
static void levels(int* v) {
	static const uint8_t wave[8] = { 4, 0, 1, 2, 0, 0, 0, 0 };
	v[0] = a.playingCh1 ? 2 * a.ch1.sample - a.ch1.envelope.currentVolume : 0;
	v[1] = a.playingCh2 ? 2 * a.ch2.sample - a.ch2.envelope.currentVolume : 0;
	v[2] = a.playingCh3 && a.ch3.volume ? 2 * a.ch3.sample - (15 >> wave[a.ch3.volume & 7]) : 0;
	v[3] = a.playingCh4 ? 2 * a.ch4.sample - a.ch4.envelope.currentVolume : 0;
}

static void put32(uint8_t* p, uint32_t v) { p[0] = v; p[1] = v >> 8; p[2] = v >> 16; p[3] = v >> 24; }

int main(int argc, char** argv) {
	if (argc < 5) {
		fprintf(stderr, "usage: apurender LOG OUT.wav START SECONDS [gb|gba] [ideal|hw|res=N] [ch=12345]\n");
		return 1;
	}
	int hw = 0, fixed = -1, mask = 31, i, j;
	for (i = 5; i < argc; ++i) {
		if (!strcmp(argv[i], "gba")) gba = 1;
		else if (!strcmp(argv[i], "hw")) hw = 1;
		else if (!strncmp(argv[i], "res=", 4)) { hw = 1; fixed = atoi(argv[i] + 4) & 3; }
		else if (!strncmp(argv[i], "ch=", 3)) {
			for (mask = 0, j = 3; argv[i][j]; ++j) mask |= 1 << (argv[i][j] - '1');
		}
	}
	FILE* f = fopen(argv[1], "rb");
	if (!f) {
		fprintf(stderr, "cannot read %s\n", argv[1]);
		return 1;
	}
	fseek(f, 0, SEEK_END);
	size_t n = ftell(f) / sizeof(struct AudioWrite);
	struct AudioWrite* log = malloc(n * sizeof(*log) + 1);
	rewind(f);
	n = fread(log, sizeof(*log), n, f);
	fclose(f);

	double start = atof(argv[3]), seconds = atof(argv[4]);
	size_t outs = (size_t) (seconds * 48000), steps = (size_t) ((seconds + 0.01) * 1048576) + 2 * TAPS;
	float* mix = calloc(steps * 2, sizeof(float));
	int64_t first = (int64_t) (start * 1048576) - TAPS;	/* the step mix[0] is */

	mTimingInit(&timing, &relative, &nextEvent);
	GBAudioInit(&a, 0, &nr52, gba ? GB_AUDIO_GBA : GB_AUDIO_CGB);
	a.timing = &timing;
	a.timingFactor = 4;
	a.frameEvent.context = &a;
	GBAudioReset(&a);
	mTimingDeschedule(&timing, &a.frameEvent);
	mTimingDeschedule(&timing, &a.sampleEvent);

	/* time in the core is 32 bits: it starts at the last time the sound was switched on or 60 s before the part,
	 * whatever is later written comes after; the registers up to there are written at once */
	size_t w = 0;
	int64_t t0 = (first - 40LL * 1048576) * STEP;
	if (t0 < 0) t0 = 0;
	uint64_t seq = SEQ;
	int64_t s;
	int left = 0, right = 0;
	for (s = t0 / STEP; s < first + (int64_t) steps; ++s) {
		int64_t t = s * STEP;
		while (w < n && (int64_t) log[w].time <= t) {
			int64_t at = (int64_t) log[w].time - t0;
			timing.masterCycles = at < 0 ? 0 : at;
			write1(log[w].reg, log[w].val);
			++w;
		}
		timing.masterCycles = t - t0;
		if ((uint64_t) (t - t0) >= seq) {
			GBAudioUpdateFrame(&a);
			seq += SEQ;
		}
		int r = fixed >= 0 ? fixed : res;
		if (hw && (t & ((512 >> r) - 1))) {
			if (s >= first) {
				mix[(s - first) * 2] = left;
				mix[(s - first) * 2 + 1] = right;
			}
			continue;
		}
		GBAudioRun(&a, t - t0, 15);
		if (s < first && !hw) {
			continue;
		}
		int v[4], l = 0, rr = 0;
		levels(v);
		if ((mask & 1) && a.ch1Left) l += v[0];
		if ((mask & 2) && a.ch2Left) l += v[1];
		if ((mask & 4) && a.ch3Left) l += v[2];
		if ((mask & 8) && a.ch4Left) l += v[3];
		if ((mask & 1) && a.ch1Right) rr += v[0];
		if ((mask & 2) && a.ch2Right) rr += v[1];
		if ((mask & 4) && a.ch3Right) rr += v[2];
		if ((mask & 8) && a.ch4Right) rr += v[3];
		if (!a.enable) l = rr = 0;
		l *= 1 + a.volumeLeft;		/* +/-120 a channel at full volume, of the GBA's 10 bits */
		rr *= 1 + a.volumeRight;
		if (mask & 16) {	/* +/-$200 at 100 %, bit 2 */
			int d = fifo * (cnth & 4 ? 4 : 2);
			if (cnth & 0x200) l += d;
			if (cnth & 0x100) rr += d;
		}
		if (hw) {
			int cut = ~((2 << r) - 1);
			l = ((l + 0x200) & cut) - 0x200;
			rr = ((rr + 0x200) & cut) - 0x200;
			if (l > 0x1FF) l = 0x1FF;
			if (rr > 0x1FF) rr = 0x1FF;
		}
		left = l;
		right = rr;
		if (s >= first) {
			mix[(s - first) * 2] = l;
			mix[(s - first) * 2 + 1] = rr;
		}
	}

	/* 1048576 -> 48000 Hz: windowed sinc, 20 kHz */
	for (i = 0; i < PHASES; ++i) {
		double sum = 0;
		for (j = 0; j < 2 * TAPS; ++j) {
			double x = j - TAPS + 1 - (double) i / PHASES, c = 2 * 20000.0 / 1048576;
			double y = x == 0 ? c : sin(M_PI * c * x) / (M_PI * x);
			double u = x / TAPS;
			y *= fabs(u) >= 1 ? 0 : 0.42 + 0.5 * cos(M_PI * u) + 0.08 * cos(2 * M_PI * u);
			fir[i][j] = y;
			sum += y;
		}
		for (j = 0; j < 2 * TAPS; ++j) fir[i][j] /= sum;
	}
	int16_t* pcm = malloc(outs * 4 + 4);
	double hp[2] = { 0, 0 }, last[2] = { 0, 0 }, k = exp(-2 * M_PI * 30 / 48000);
	size_t o;
	/* the high-pass starts settled: at the middle of the first 50 ms, else a part that starts in a tone clicks */
	size_t settle = steps < 52429 ? steps : 52429;
	for (o = 0; o < settle; ++o) {
		last[0] += mix[2 * o] / settle;
		last[1] += mix[2 * o + 1] / settle;
	}
	for (o = 0; o < outs; ++o) {
		double pos = o * (1048576.0 / 48000);
		size_t p = (size_t) pos;
		int ph = (int) ((pos - p) * PHASES), c;
		float y[2] = { 0, 0 };
		const float* m = mix + 2 * (p + 1);
		for (j = 0; j < 2 * TAPS; ++j) {
			y[0] += fir[ph][j] * m[2 * j];
			y[1] += fir[ph][j] * m[2 * j + 1];
		}
		for (c = 0; c < 2; ++c) {
			hp[c] = k * (hp[c] + y[c] - last[c]);
			last[c] = y[c];
			double q = hp[c] * 32;		/* +/-512 -> +/-16384 */
			pcm[2 * o + c] = q > 32767 ? 32767 : q < -32768 ? -32768 : (int16_t) lrint(q);
		}
	}
	uint8_t head[44] = "RIFF....WAVEfmt ";
	put32(head + 4, 36 + outs * 4); put32(head + 16, 16); put32(head + 20, 1 | 2 << 16); put32(head + 24, 48000);
	put32(head + 28, 192000); put32(head + 32, 4 | 16 << 16); memcpy(head + 36, "data", 4); put32(head + 40, outs * 4);
	f = fopen(argv[2], "wb");
	if (!f || fwrite(head, 44, 1, f) != 1 || fwrite(pcm, 4, outs, f) != outs || fclose(f)) {
		fprintf(stderr, "cannot write %s\n", argv[2]);
		return 1;
	}
	return 0;
}
