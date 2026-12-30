/* The pictures of a run for the picture test (bildtest.py): every different 160x144 picture once, and which one every frame shows.
 * OUT.idx: u32 GB frame, u32 number of the picture, a frame each; OUT.pix: the pictures, 160x144 words of 15 bits (r | g<<5 | b<<10); OUT.sum: u64 checksum a picture */
struct Bilder { FILE *idx, *pix, *sum; uint64_t* tab; uint32_t* nr; uint32_t room, n; };
static struct Bilder* bilderAuf(const char* out) {
	struct Bilder* b = calloc(1, sizeof(*b)); char p[1000];
	snprintf(p, sizeof(p), "%s.idx", out); b->idx = fopen(p, "wb");
	snprintf(p, sizeof(p), "%s.pix", out); b->pix = fopen(p, "wb");
	snprintf(p, sizeof(p), "%s.sum", out); b->sum = fopen(p, "wb");
	b->room = 1 << 17; b->tab = calloc(b->room, 8); b->nr = calloc(b->room, 4);
	if (!b->idx || !b->pix || !b->sum) { fprintf(stderr, "cannot write %s\n", out); exit(1); }
	return b;
}
static uint64_t summe(const void* p, size_t n) {	/* n: a multiple of 8 */
	const uint64_t* q = p; uint64_t h = 0x243F6A8885A308D3ull;
	for (size_t i = 0; i < n / 8; ++i) { h = (h ^ q[i]) * 0x9E3779B97F4A7C15ull; h ^= h >> 29; }
	return h ? h : 1;
}
static uint32_t bildDazu(struct Bilder* b, uint32_t gb, const uint16_t* px) {
	uint64_t h = summe(px, 160 * 144 * 2); uint32_t i = h % b->room, o[2] = { gb, 0 };
	while (b->tab[i] && b->tab[i] != h) i = (i + 1) % b->room;
	if (!b->tab[i]) { b->tab[i] = h; b->nr[i] = b->n++; fwrite(px, 2, 160 * 144, b->pix); fwrite(&h, 8, 1, b->sum); }
	o[1] = b->nr[i]; fwrite(o, 4, 2, b->idx); return o[1];
}
static void bilderZu(struct Bilder* b) { fclose(b->idx); fclose(b->pix); fclose(b->sum); free(b->tab); free(b->nr); free(b); }
static inline uint16_t bild15(uint32_t c) { return (c >> 3 & 31) | (c >> 11 & 31) << 5 | (c >> 19 & 31) << 10; }
/* The sprites of line y in the order a grey Game Boy gives them priority: the first ten of the table on the line, the one with the smaller X over the others, then the first in the table. (A Game Boy Color takes the table's order.
 * mGBA 0.10.3 does so for all of them: "TODO: Sort" in gb/renderers/software.c.) The others are put off the screen */
static void figurenVorrang(uint8_t* z, const uint8_t* q, int y, int h) {
	int n = 0, idx[10]; memset(z, 0, 160);
	for (int i = 0; i < 40 && n < 10; ++i) { int t = q[i * 4] - 16; if (y >= t && y < t + h) idx[n++] = i; }
	for (int i = 1; i < n; ++i) for (int k = i; k && q[idx[k - 1] * 4 + 1] > q[idx[k] * 4 + 1]; --k) { int t = idx[k]; idx[k] = idx[k - 1]; idx[k - 1] = t; }
	for (int i = 0; i < n; ++i) memcpy(z + i * 4, q + idx[i] * 4, 4);
}
/* What is kept of the GB's state at the end of every frame (OUT.st). sv, sr: a sum for every 256 bytes of video RAM (both banks) and of work RAM ($C000-$DFFF, then banks 2-7), sh: of $FF80-$FFFE */
struct __attribute__((packed)) Stand { uint32_t f; uint64_t v; uint8_t r[16], oam[160], pal[128]; uint16_t s[154], sv[64], sr[128], sh; };
static void standRam(struct Stand* o, const uint8_t* vram, const uint8_t* ram, const uint8_t* ram2, const uint8_t* hram, int farbe) {
	uint8_t h[128]; memset(h, 0, 128); memcpy(h, hram, 127); o->sh = (uint16_t) summe(h, 128);
	for (int i = 0; i < (farbe ? 64 : 32); ++i) o->sv[i] = (uint16_t) summe(vram + i * 256, 256);
	for (int i = 0; i < (farbe ? 128 : 32); ++i) o->sr[i] = (uint16_t) summe(i < 32 ? ram + i * 256 : ram2 + (i - 32) * 256, 256);
}
/* The window as the GB has it, where mGBA 0.10.3's picture unit differs (it needs WX in reach on the very line of WY, and counts the window's lines from there): it can show once LY was WY with the window on, at
 * the beginning of that line or at its end (switched on during that line will do, if WY stays as it is until the next one: Duke Nukem's menu, LYC = WY = 15; Tsuri Sensei 2 moves WY on in the same line, and its window comes later), whatever WX was then; and its own lines count only where it is shown (WX up to 166).
 * In a line the game writes in the middle of (it is drawn in parts, VON to BIS) the window begins where the line comes to its column: before that nothing of it is there and the line does not count for it (Final Fantasy
 * Legend II hides it from line 69 to 75, with WX written at the beginning of the line), after that WX no longer matters in this line, and a WX the line is already past does not start it.
 * MALE draws a part of a line that way: MAL is the unit's drawRange, which goes by hasWindow and draws the window's line y - wy - currentWy */
struct GBVideoSoftwareRenderer;
#define MALE(mal, r, f, von, bis, y) do { if ((bis) <= (von)) break; const uint8_t wx_ = (r)->wx; \
	if (!(von)) { if (!(y)) (f)->da = 0, (f)->n = 0; else if ((f)->war) ++(f)->n; (f)->war = 0; if (((r)->lcdc & 0x20) && ((r)->wy == (y) || (y) && (r)->wy == (y) - 1) || (f)->vor && (f)->vor <= (y) + 1) (f)->da = 1; (f)->vor = 0; } \
	int an_ = (f)->da && ((r)->lcdc & 0x20); if (an_ && !(f)->war && wx_ <= 166 && wx_ - 7 < (bis) && (!(von) || wx_ - 7 >= (von))) (f)->war = 1, (f)->wx = wx_; \
	int zeigt_ = an_ && (f)->war; if (zeigt_) (r)->wx = (f)->wx; \
	(r)->hasWindow = zeigt_; (r)->currentWx = 0; (r)->currentWy = (uint8_t) (zeigt_ ? (y) - (r)->wy - (f)->n : (y) - (r)->wy + 1); mal((struct GBVideoRenderer*) (r), von, bis, y); (r)->wx = wx_; } while (0)
struct Fenster { int da, n, war, vor, wx; };	/* vor: a line + 1 that was WY's with the window on when it or the next one began, noted where registers are written: Nettou Samurai Spirits has it on in the VBlank, off in line 0 (WY 0) and on again at line 36 for its banner */
