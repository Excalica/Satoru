/* The sound registers a run writes, with their times: for gbaharness (the GBA's) and gbref (the GB's).
 * apurender makes the sound from it, audiotest.py compares. Included once per tool; the linker's --wrap
 * (AUDIO_WRAP in build.sh) sends mGBA's register writes through here on their way.
 *
 * The file: 16 bytes per write, little-endian: u64 time in 1/16777216 s, u32 GB/GBA frame, u8 register,
 * u8 value, u16 0. Register: the low byte of the GB's address ($10-$26); $30-$3F wave RAM by the byte; $88/$89
 * SOUNDBIAS, $82/$83 SOUNDCNT_H and $A0 a sample that Direct Sound A puts out, signed (GBA); NR30 as the GBA has it (its bank bits too).
 */
#include <mgba/internal/gb/audio.h>

struct AudioWrite { uint64_t time; uint32_t frame; uint8_t reg, val; uint16_t zero; };
static struct AudioWrite* audioLog;
static size_t audioCount, audioRoom;
static struct mCore* audioCore;		/* (set once the core runs: its frame counter) */

static void audioNote(uint64_t time, int reg, int val) {
	if (audioCount && time < audioLog[audioCount - 1].time) {
		audioCount = 0;			/* the machine was reset, or an earlier state loaded */
	}
	if (audioCount == audioRoom) {
		audioRoom = audioRoom ? audioRoom * 2 : 65536;
		audioLog = realloc(audioLog, audioRoom * sizeof(*audioLog));
	}
	audioLog[audioCount++] = (struct AudioWrite) { time, audioCore ? audioCore->frameCounter(audioCore) : 0, reg, val, 0 };
}
static int audioWriteLog(const char* path) {
	FILE* f = fopen(path, "wb");
	int ok = f && fwrite(audioLog, sizeof(*audioLog), audioCount, f) == audioCount;
	return (f && !fclose(f)) && ok;
}

static int audioSkip(int reg);		/* the tool's: is this only the other half of a byte written */
#define AUDIO_NR(n) \
	void __real_GBAudioWriteNR##n(struct GBAudio*, uint8_t); \
	void __wrap_GBAudioWriteNR##n(struct GBAudio* audio, uint8_t value) { \
		int reg = 0x##n, r = (reg >> 4) * 5 + (reg & 15) + 0x0B; /* NR10 $10, NR21 $16, NR30 $1A, NR41 $20, NR50 $24 */ \
		if (audioSkip(r)) { \
			return; \
		} \
		audioNote(mTimingGlobalTime(audio->timing) * (4 / audio->timingFactor), r, value); \
		__real_GBAudioWriteNR##n(audio, value); \
	}
AUDIO_NR(10) AUDIO_NR(11) AUDIO_NR(12) AUDIO_NR(13) AUDIO_NR(14)
AUDIO_NR(21) AUDIO_NR(22) AUDIO_NR(23) AUDIO_NR(24)
AUDIO_NR(30) AUDIO_NR(31) AUDIO_NR(32) AUDIO_NR(33) AUDIO_NR(34)
AUDIO_NR(41) AUDIO_NR(42) AUDIO_NR(43) AUDIO_NR(44)
AUDIO_NR(50) AUDIO_NR(51) AUDIO_NR(52)
