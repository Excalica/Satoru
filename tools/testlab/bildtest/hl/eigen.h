/* The picture the GB would show for the state Satoru is in: mGBA's GB picture unit (gb/renderers/software.c), hung on Satoru's own GB memory and registers, line by line.
 * So a run that goes another way than in mGBA (random numbers, a frame sooner or later) can be checked all the same, and what differs is Satoru's drawing alone.
 * Satoru's code gets breakpoints at the end of each GB line and where the game writes a video register: before the write the lines that are over are drawn with the old values.
 * eigen OUT VON [nur] NAME=ADDR ..  (from GB frame VON on; nur: only OUT.st; names: below; ADDR in hex; hooks: he line end, h0 line 0, hf line 144, hw a write, up to 16)
 * OUT.idx/pix/sum: the pictures (bildspeicher.h) a GB frame each; OUTobj, OUTwin: the same without sprites, without window; OUTfrueh: with what is written at the end of a line counted for that line, OUTspaet: with what is written in the middle of a line counted from the next one on; OUTende: with the video RAM as it is at the end of the frame (where the game writes tiles or maps
 * while the lines are shown, the GB's picture is torn; Satoru takes them at one time: that is no error); OUT.st: as gbref's bild: the state at the end of every frame. The record's r[12] is 1 while Satoru shows its loading notice, r[13]: 0 grey, 1 Super Game Boy, 2 colour; r[14] is 1 if the video RAM changed during the lines, r[15] is 1 if a picture says nothing (LCD off in the lines, SGB mask) */
#include <mgba/internal/gb/gb.h>
#include <mgba/internal/gb/video.h>
#include <mgba/internal/gb/renderers/software.h>
enum { E_LCDC, E_SCY, E_SCX, E_WY, E_WX, E_BGP, E_OBP0, E_OBP1, E_SCANLINE, E_OAMPOS, E_OAMDIRTY, E_OAMW, E_OAMS, E_MASK, E_STAT, E_VRAM, E_PAL, E_SGBPAL, E_SGBATTR, E_GBC, E_SGB, E_FRAME, E_LADE, E_WRAM, E_WRAM2, E_HRAM, E_DMAMODE, E_DMABASIS, E_PAKET0, E_PAKET1, E_N };
static const char* const eigenName[E_N] = { "lcdc", "scy", "scx", "wy", "wx", "bgp", "obp0", "obp1", "scanline", "oampos", "oamdirty", "oamw", "oams", "mask", "stat", "vram", "pal", "sgbpal", "sgbattr", "gbc", "sgb", "frame", "lade", "wram", "wram2", "hram", "dmamode", "dmabasis", "paket0", "paket1" };
static struct Eigen {
	int an, nur, n, linie, x, fertig, stumm, modell; uint32_t a[E_N]; uint8_t* p[E_N]; struct { uint32_t adr, op; int art; } h[24]; uint32_t von;
	struct GBVideoSoftwareRenderer r[10]; color_t bild[10][160 * 144]; struct Fenster fen[10]; union GBOAM reihe; struct Zeile { uint8_t reg[8]; uint16_t pal[64]; union GBOAM oam; int da; } z[144], fr[144], sp[145], links[144]; uint64_t anfang; union GBOAM oam; uint8_t attr[5 * 18]; uint8_t reg[8]; uint16_t pal[64]; bool neu; uint8_t vram[0x4000]; uint16_t s[154]; struct Bilder* b[10]; FILE* st;
	struct { struct Zeile z[144], links[144]; uint8_t vram[0x4000]; uint32_t f; int da; } farb[4];	/* the last pictures with BG colours written in their lines: OUTfarbe */
} E;
static struct GBA* eGba; static void (*eigenAlt)(struct ARMCore*, int);
static uint8_t* eigenPtr(uint32_t a) { return (a >> 24) == 2 ? (uint8_t*) eGba->memory.wram + (a & 0x3FFFF) : (a >> 24) == 3 ? (uint8_t*) eGba->memory.iwram + (a & 0x7FFF) : NULL; }
static uint32_t eigenW(int i) { uint32_t v; memcpy(&v, E.p[i], 4); return v; }
static void eigenOam(void) { uint8_t* q = eigenPtr(eigenW(*E.p[E_OAMDIRTY] & 0x80 ? E_OAMS : E_OAMW)); if (q) memcpy(&E.oam, q, 160); }
/* The WayForward games (Shantae, Wendy, Sabrina, WWF Betrayal): Satoru keeps the sprite tiles they send by DMA as packets (dma.c RegisterDmaPackets) and takes them to the display from the ROM. Its GB video RAM does not
 * get them in the normal picture. So here they are put in, as the game has them. */
static uint8_t* eigenVram(void) {
	uint8_t* q = E.p[E_VRAM]; if (E.modell != 2 || !E.p[E_DMAMODE] || *E.p[E_DMAMODE] != 2 || !E.p[E_PAKET0] || !E.p[E_PAKET1] || !E.p[E_DMABASIS]) return q;
	uint32_t basis = eigenW(E_DMABASIS); memcpy(E.vram, q, 0x4000);
	for (int b = 0; b < 2; ++b) for (int i = 0; i < 24; ++i) {
		struct { uint16_t ziel, laenge; uint32_t quelle; } k; memcpy(&k, E.p[E_PAKET0 + b] + i * 8, 8); if (!k.ziel) break;
		uint32_t z = k.ziel - basis; uint8_t* v = (k.quelle >> 24) >= 8 && (k.quelle >> 24) < 14 ? (uint8_t*) eGba->memory.rom + (k.quelle & 0x1FFFFFF) : eigenPtr(k.quelle);
		if (v && z + k.laenge <= 0x1800) memcpy(E.vram + b * 0x2000 + z, v, k.laenge);
	}
	return E.vram;
}
static void eigenAbgleich(void) {	/* what the game has written since the last time -> the picture units */
	static const uint16_t adr[8] = { 0x40, 0x42, 0x43, 0x4A, 0x4B, 0x47, 0x48, 0x49 };
	for (int i = 0; i < (E.modell == 2 ? 5 : 8); ++i) {	/* (a colour game: BGP, OBP0, OBP1 mean nothing) */
		uint8_t v = *E.p[E_LCDC + i];
		if (v != E.reg[i] || E.neu) { E.reg[i] = v; for (int k = 0; k < 3; ++k) E.r[k].d.writeVideoRegister(&E.r[k].d, adr[i], v); }
	}
	if (E.modell == 2) {
		const uint16_t* q = (const uint16_t*) E.p[E_PAL];
		for (int i = 0; i < 64; ++i) if ((q[i] & 0x7FFF) != E.pal[i] || E.neu) { E.pal[i] = q[i] & 0x7FFF; for (int k = 0; k < 3; ++k) E.r[k].d.writePalette(&E.r[k].d, i, E.pal[i]); }
	} else if (E.modell == 1) {
		const uint16_t* q = (const uint16_t*) E.p[E_SGBPAL];
		for (int i = 0; i < 16; ++i) { uint16_t v = (i & 3 ? q[i] : q[0]) & 0x7FFF; if (v != E.pal[i] || E.neu) { E.pal[i] = v; for (int k = 0; k < 3; ++k) E.r[k].palette[i] = mColorFrom555(v); } }
	} else if (E.neu) {
		static const uint16_t grau[4] = { 0x7FFF, 0x56B5, 0x294A, 0 };
		for (int k = 0; k < 3; ++k) for (int i = 0; i < 4; ++i) E.r[k].palette[i] = mColorFrom555(grau[i]);
	}
	E.neu = false;
}
static void eigenZeichne(int bis) {	/* the lines before BIS */
	if (E.linie < bis && E.linie < 144) { uint8_t* v = eigenVram(); for (int k = 0; k < 10; ++k) E.r[k].d.vram = v; }
	while (E.linie < bis && E.linie < 144) {
		if (!E.x) E.links[E.linie].da = 0;
		if (E.modell == 1 && !(E.linie & 7)) {
			const uint8_t* q = E.p[E_SGBATTR] + (E.linie >> 3) * 20; uint8_t* z = E.attr + (E.linie >> 3) * 5; memset(z, 0, 5);
			for (int x = 0; x < 20; ++x) z[x >> 2] |= (q[x] & 3) << (2 * (3 - (x & 3)));
		}
		if (!(E.reg[0] & 0x80)) E.stumm = 1;
		memcpy(E.z[E.linie].reg, E.reg, 8); memcpy(E.z[E.linie].pal, E.pal, 128); if (E.modell == 2) memcpy(&E.reihe, &E.oam, 160); else figurenVorrang((uint8_t*) &E.reihe, (const uint8_t*) &E.oam, E.linie, E.reg[0] & 4 ? 16 : 8);
		memcpy(&E.z[E.linie].oam, &E.reihe, 160);
		for (int k = 0; k < 3; ++k) MALE(E.r[k].d.drawRange, &E.r[k], &E.fen[k], E.x, 160, E.linie);
		E.z[E.linie].da = E.fen[0].da; E.x = 0;
		E.fertig = 0; ++E.linie;
	}
}
static void eigenTeil(int y, int32_t cyc, int32_t pos) {	/* a write while line Y is shown: its left part with the old values, the rest with the new ones, as the Game Boy and mGBA do it.
	 * The column comes from the time left in Satoru's line (16 a dot, 32 in double speed): 371 dots left at column 0 without fine scroll, and the write comes 8 dots after its instruction began. Measured against
	 * mGBA's own run (Arctic Zone, line 39: 124 to 135 there, 128 to 135 here) */
	if (y >= 144 || (*E.p[E_STAT] & 1) || cyc < pos || E.linie != y) return;
	int x = 379 - (cyc >> (pos > 300 * 16 ? 5 : 4)) - (E.reg[2] & 7); if (x > 160) x = 160;
	if (x <= E.x) return;
	uint8_t* v = eigenVram(); for (int k = 0; k < 10; ++k) E.r[k].d.vram = v;
	if (E.modell == 1 && !(y & 7) && !E.x) {	/* (as eigenZeichne: the SGB's colours of this cell row) */
		const uint8_t* q = E.p[E_SGBATTR] + (y >> 3) * 20; uint8_t* z = E.attr + (y >> 3) * 5; memset(z, 0, 5);
		for (int i = 0; i < 20; ++i) z[i >> 2] |= (q[i] & 3) << (2 * (3 - (i & 3)));
	}
	if (!(E.reg[0] & 0x80)) E.stumm = 1;
	if (E.modell == 2) memcpy(&E.reihe, &E.oam, 160); else figurenVorrang((uint8_t*) &E.reihe, (const uint8_t*) &E.oam, y, E.reg[0] & 4 ? 16 : 8);
	for (int k = 0; k < 3; ++k) MALE(E.r[k].d.drawRange, &E.r[k], &E.fen[k], E.x, x, y);
	/* (for OUTende, eigenNoch: one split a line, the last one) */
	memcpy(E.links[y].reg, E.reg, 8); memcpy(E.links[y].pal, E.pal, 128); memcpy(&E.links[y].oam, &E.reihe, 160); E.links[y].da = x;
	E.x = x;
}
static void eigenVor(int y) { if (y < 144 && (E.reg[0] & 0xA0) == 0xA0 && (E.reg[3] == y || y && E.reg[3] == y - 1)) for (int k = 0; k < 3; ++k) if (!E.fen[k].vor) E.fen[k].vor = E.reg[3] + 1; }	/* as line y begins: is it WY's, or was the one that ends here, with the window on? (bildspeicher.h MALE) */
static void eigenSetze(struct GBVideoSoftwareRenderer* q, const struct Zeile* alt, const struct Zeile* neu) {	/* from the registers and colours of ALT to those of NEU (ALT NULL: all of them) */
	static const uint16_t adr[8] = { 0x40, 0x42, 0x43, 0x4A, 0x4B, 0x47, 0x48, 0x49 };
	for (int i = 0; i < (E.modell == 2 ? 5 : 8); ++i) if (!alt || neu->reg[i] != alt->reg[i]) q->d.writeVideoRegister(&q->d, adr[i], neu->reg[i]);
	if (E.modell == 2) { for (int i = 0; i < 64; ++i) if (!alt || neu->pal[i] != alt->pal[i]) q->d.writePalette(&q->d, i, neu->pal[i]); }
	else if (!alt) memcpy(q->palette, E.r[0].palette, sizeof(q->palette));
	q->d.oam = (union GBOAM*) &neu->oam;
}
static void eigenMal(int k, const struct Zeile* z, const struct Zeile* links, uint8_t* vram) {	/* the picture again, line by line with the registers, colours and sprites of Z, but with the video RAM of now (line 144) */
	struct GBVideoSoftwareRenderer* q = &E.r[k]; q->d.vram = vram;
	for (int y = 0; y < 144; ++y) {
		const struct Zeile *l = links ? &links[y] : NULL, *alt = y ? &z[y - 1] : NULL; int x = l ? l->da : 0; if (z[y].da) E.fen[k].vor = 1;
		if (x) { eigenSetze(q, alt, l); MALE(q->d.drawRange, q, &E.fen[k], 0, x, y); alt = l; }	/* (a line the game wrote in the middle of: eigenTeil) */
		eigenSetze(q, alt, &z[y]); MALE(q->d.drawRange, q, &E.fen[k], x, 160, y); q->d.finishScanline(&q->d, y);
	}
	q->d.finishFrame(&q->d);
}
static void eigenNoch(int k, const struct Zeile* z) { eigenMal(k, z, z == E.z ? E.links : NULL, eigenVram()); }
static int eigenAnderswo(int a, int b) { return E.modell == 2 ? memcmp(E.z[a].pal, E.z[b].pal, 64) : E.z[a].reg[5] != E.z[b].reg[5]; }	/* the BG's colours (grey games: BGP) in lines a and b: not the same? */
static void eigenFarbe(uint32_t f, int* da) {	/* OUTfarbe, farbe2 to farbe4: the last pictures (up to four, up to 8 frames back) with BG colours written in their lines and none behind them in the VBlank, as they were, but all in the colours that this one has at line 75, if they are those of its
	 * line 0: what the full screen makes of the one it has drawn (FS_COLDONE). On a GB such a picture is there for 1/60 s */
	int neu = -1, frei = -1; for (int i = 0; i < 4; ++i) { da[i] = 0; if (E.farb[i].da && f - E.farb[i].f > 8) E.farb[i].da = 0; if (!E.farb[i].da) frei = i; }
	for (int i = 0; i < 4; ++i) if (E.farb[i].da == 1) {	/* noted a frame ago: a sky or a status bar gets its first line's colours again in the VBlank */
		struct Zeile* l = &E.farb[i].z[143]; E.farb[i].da = E.farb[i].f == f - 1 && (E.modell == 2 ? !memcmp(l->pal, E.z[0].pal, 64) : l->reg[5] == E.z[0].reg[5]) ? 2 : 0;
	}
	if (!eigenAnderswo(0, 75)) for (int i = 0; i < 4; ++i) if (E.farb[i].da) {
		for (int y = 0; y < 144; ++y) for (int j = 0; j < 2; ++j) { struct Zeile* z = j ? &E.farb[i].links[y] : &E.farb[i].z[y]; memcpy(z->pal, E.z[75].pal, 128); memcpy(z->reg + 5, E.z[75].reg + 5, 3); }
		eigenMal(6 + i, E.farb[i].z, E.farb[i].links, E.farb[i].vram); da[i] = 1;
	}
	if (eigenAnderswo(0, 143)) {
		if (frei < 0) for (int i = 0; i < 4; ++i) if (!E.farb[i].da) frei = i;
		if (frei < 0) { frei = 0; for (int i = 1; i < 4; ++i) if (E.farb[i].f < E.farb[frei].f) frei = i; }
		neu = frei; memcpy(E.farb[neu].z, E.z, sizeof(E.z)); memcpy(E.farb[neu].links, E.links, sizeof(E.links)); memcpy(E.farb[neu].vram, eigenVram(), E.modell == 2 ? 0x4000 : 0x2000); E.farb[neu].f = f; E.farb[neu].da = 1;
	}
}
static int eigenAnders(const struct Zeile* z) { for (int y = 0; y < 144; ++y) if (memcmp(E.z[y].reg, z[y].reg, 8) || memcmp(E.z[y].pal, z[y].pal, 128) || memcmp(&E.z[y].oam, &z[y].oam, 160)) return 1; return 0; }
static void eigenMerke(struct Zeile* z, int y) {	/* what line Y would have with the registers, colours and sprites of now */
	memcpy(z->reg, E.reg, 8); memcpy(z->pal, E.pal, 128); eigenOam(); if (E.modell == 2) memcpy(&z->oam, &E.oam, 160); else figurenVorrang((uint8_t*) &z->oam, (const uint8_t*) &E.oam, y, E.reg[0] & 4 ? 16 : 8);
}
static void eigenAuf(void) {
	E.modell = *E.p[E_GBC] ? 2 : *E.p[E_SGB] ? 1 : 0;
	for (int k = 0; k < 10; ++k) {
		GBVideoSoftwareRendererCreate(&E.r[k]); E.r[k].outputBuffer = E.bild[k]; E.r[k].outputBufferStride = 160; E.r[k].d.vram = E.p[E_VRAM]; E.r[k].d.oam = &E.reihe; E.r[k].d.sgbAttributes = E.attr;
		E.r[k].d.init(&E.r[k].d, E.modell == 2 ? GB_MODEL_CGB : GB_MODEL_SGB, false); E.r[k].d.sgbRenderMode = 0; if (k == 1) E.r[k].d.disableOBJ = true; if (k == 2) E.r[k].d.disableWIN = true;
	}
	E.neu = true; for (int i = 0; i < 4; ++i) E.farb[i].da = 0; E.linie = 0; E.fertig = 1; E.stumm = 1; memset(E.s, 0, sizeof(E.s)); memset(E.attr, 0, sizeof(E.attr));
}
static void eigenHaken(struct ARMCore* cpu, int art, uint32_t adr) {
	int modell = *E.p[E_GBC] ? 2 : *E.p[E_SGB] ? 1 : 0;
	if (!E.an || modell != E.modell) { eigenAuf(); E.an = 1; }
	int y = *E.p[E_SCANLINE]; int32_t pos, cyc = cpu->gprs[8]; memcpy(&pos, E.p[E_OAMPOS], 4);
	eigenAbgleich();
	if (art == 0) {		/* the end of line y */
		if (y < 144) { eigenMerke(&E.fr[y], y); eigenMerke(&E.sp[y + 1], y + 1); E.sp[y + 1].da = 0; }	/* OUTfrueh: what is written at a line's end (in its HBlank as Satoru counts it) counts for this line already; OUTspaet: what is written in the middle of a line counts from the next one on */
		eigenZeichne(y + 1); eigenVor(y + 1); if (y < 144) E.fr[y].da = E.z[y].da;
		if (!E.fertig) { for (int k = 0; k < 3; ++k) E.r[k].d.finishScanline(&E.r[k].d, E.linie - 1); E.fertig = 1; }
		eigenOam();
	} else if (art == 1) {	/* line 0 begins */
		eigenVor(0); eigenMerke(&E.sp[0], 0); E.sp[0].da = E.fen[0].vor == 1; E.linie = 0; E.x = 0; E.fertig = 1; eigenOam(); if (!E.nur) E.anfang = summe(eigenVram(), modell == 2 ? 0x4000 : 0x2000);
	} else if (art == 2) {	/* line 144: the picture is there */
		if (!E.nur) eigenZeichne(144);
		{	/* (to try the test itself: BT_STOERE=FRAME:OFFSET:LENGTH takes so many bytes out of the video RAM at that GB frame) */
			static unsigned sf, so, sl; static int da = -1; if (da < 0) { const char* q = getenv("BT_STOERE"); da = q && sscanf(q, "%u:%x:%u", &sf, &so, &sl) == 3; }
			if (da && eigenW(E_FRAME) == sf) memset(E.p[E_VRAM] + so, 0, sl);
		}
		uint32_t f = eigenW(E_FRAME) + 1;
		if (f >= E.von) {
			static uint16_t px[160 * 144]; uint64_t jetzt = summe(eigenVram(), modell == 2 ? 0x4000 : 0x2000); int anders = !E.nur && E.anfang != jetzt;
			if (anders) eigenNoch(3, E.z);
			int frueh = !E.nur && eigenAnders(E.fr), spaet = !E.nur && eigenAnders(E.sp); if (frueh) eigenNoch(4, E.fr); if (spaet) eigenNoch(5, E.sp);
			int farbe[4] = { 0 }; if (!E.nur) eigenFarbe(f, farbe);
			{	/* BT_ZEILEN=FRAME:FILE: the registers every line of that GB frame was drawn with, where they change (zeilen.py) */
				static unsigned zf; static char zp[300]; static int da = -1; if (da < 0) { const char* q = getenv("BT_ZEILEN"); da = q && sscanf(q, "%u:%299s", &zf, zp) == 2; }
				if (da && f == zf && !E.nur) {
					FILE* z = fopen(zp, "w"); uint64_t ap = 0, ao = 0;
					for (int y = 0; y < 144; ++y) { uint64_t p = summe(E.z[y].pal, 128), o = summe(&E.z[y].oam, 160); if (!y || memcmp(E.z[y].reg, E.z[y - 1].reg, 8) || p != ap || o != ao) { fprintf(z, "%3d LCDC %02x SCY %3d SCX %3d WY %3d WX %3d BGP %02x OBP %02x %02x%s%s\n", y, E.z[y].reg[0], E.z[y].reg[1], E.z[y].reg[2], E.z[y].reg[3], E.z[y].reg[4], E.z[y].reg[5], E.z[y].reg[6], E.z[y].reg[7], y && p != ap ? " Farben" : "", y && o != ao && E.modell == 2 ? " Sprites" : ""); if (!y || o != ao) { const uint8_t* q = (const uint8_t*) &E.z[y].oam; fprintf(z, "    Sprites ab Zeile %d:", y); for (int i = 0; i < 40; ++i) if (q[i * 4] && q[i * 4] < 160 && q[i * 4 + 1] && q[i * 4 + 1] < 168 && q[i * 4] - 16 + (E.z[y].reg[0] & 4 ? 16 : 8) > y) fprintf(z, " %d:%d,%d,%02x,%02x", i, q[i * 4 + 1] - 8, q[i * 4] - 16, q[i * 4 + 2], q[i * 4 + 3]); fprintf(z, "\n"); } } ap = p; ao = o; }
					fclose(z);
				}
			}
			for (int k = 0; k < 10; ++k) if (E.b[k]) {
				if (k == 3 && !anders || k == 4 && !frueh || k == 5 && !spaet || k >= 6 && !farbe[k - 6]) { uint32_t o[2] = { f, 0xFFFFFFFF }; fwrite(o, 4, 2, E.b[k]->idx); continue; }
				if (k && !memcmp(E.bild[k], E.bild[0], sizeof(E.bild[0]))) { uint32_t o[2] = { f, 0xFFFFFFFF }; fwrite(o, 4, 2, E.b[k]->idx); continue; }	/* (nothing of it in the picture: the same as OUT's) */
				for (int i = 0; i < 160 * 144; ++i) px[i] = bild15(E.bild[k][i]);
				bildDazu(E.b[k], f, px);
			}
			struct Stand o; memset(&o, 0, sizeof(o)); o.f = f; o.v = jetzt; o.r[12] = *E.p[E_LADE] == 1; o.r[13] = modell; o.r[14] = anders;
			o.r[0] = E.reg[0]; o.r[2] = E.reg[1]; o.r[3] = E.reg[2]; o.r[10] = E.reg[3]; o.r[11] = E.reg[4]; o.r[7] = E.reg[5]; o.r[8] = E.reg[6]; o.r[9] = E.reg[7]; o.r[15] = E.stumm || (modell == 1 && *E.p[E_MASK]);
			eigenOam(); memcpy(o.oam, &E.oam, 160); memcpy(o.pal, E.p[modell == 2 ? E_PAL : E_SGBPAL], modell == 2 ? 128 : 32); memcpy(o.s, E.s, sizeof(o.s)); standRam(&o, eigenVram(), E.p[E_WRAM], E.p[E_WRAM2], E.p[E_HRAM], modell == 2); fwrite(&o, sizeof(o), 1, E.st);
		}
		for (int k = 0; k < 3; ++k) E.r[k].d.finishFrame(&E.r[k].d);
		E.linie = 0; E.x = 0; E.fertig = 1; E.stumm = 0; memset(E.s, 0, sizeof(E.s));
	} else {		/* a write */
		int bis = y >= 144 || (*E.p[E_STAT] & 1) ? 0 : y + (cyc < pos); eigenZeichne(bis); int z = y < 154 ? y : 153; E.s[z] |= 1 << (art - 3); eigenTeil(y, cyc, pos);
	}
}
static void eigenBkpt(struct ARMCore* cpu, int imm) {
	uint32_t pc = cpu->gprs[ARM_PC] - 8;
	for (int i = 0; i < E.n; ++i) if (E.h[i].adr == pc) { eigenHaken(cpu, E.h[i].art, pc); ARMRunFake(cpu, E.h[i].op); return; }
	if (eigenAlt) eigenAlt(cpu, imm);
}
static int eigenAn(struct mCore* core, struct GBA* gba, char* z) {	/* -> hooks set, or 0 */
	char out[400], wort[80], p[420]; int m = 0; memset(&E, 0, sizeof(E)); eGba = gba;
	if (sscanf(z, "%399s %u%n", out, &E.von, &m) != 2) return 0;
	z += m; if (!strncmp(z, " nur", 4)) { E.nur = 1; z += 4; }
	while (sscanf(z, "%79s%n", wort, &m) == 1) {
		z += m; char* g = strchr(wort, '='); if (!g) continue; *g = 0; uint32_t a = strtoul(g + 1, NULL, 16);
		for (int i = 0; i < E_N; ++i) if (!strcmp(wort, eigenName[i])) { E.a[i] = a; E.p[i] = eigenPtr(a); }
		if (wort[0] == 'h' && E.n < 24 && (!E.nur || wort[1] == 'f')) {	/* he h0 hf, or hNN: a write of register NN (the bits of gbref's bild) */
			E.h[E.n].adr = a; E.h[E.n].op = core->busRead32(core, a); E.h[E.n].art = wort[1] == 'e' ? 0 : wort[1] == '0' && !wort[2] ? 1 : wort[1] == 'f' ? 2 : 3 + atoi(wort + 1); ++E.n;
		}
	}
	for (int i = 0; i < E_DMAMODE; ++i) if (!E.p[i]) { fprintf(stderr, "eigen: %s fehlt\n", eigenName[i]); return 0; }
	for (int i = 0; i < E.n; ++i) core->rawWrite32(core, E.h[i].adr, -1, 0xE1200070);
	struct ARMCore* cpu = gba->cpu; if (cpu->irqh.bkpt32 != eigenBkpt) { eigenAlt = cpu->irqh.bkpt32; cpu->irqh.bkpt32 = eigenBkpt; }
	static const char* const art[10] = { "", "obj", "win", "ende", "frueh", "spaet", "farbe", "farbe2", "farbe3", "farbe4" };
	for (int k = 0; k < 10 && !E.nur; ++k) { snprintf(p, sizeof(p), "%s%s", out, art[k]); E.b[k] = bilderAuf(p); }
	snprintf(p, sizeof(p), "%s.st", out); E.st = fopen(p, "wb"); return E.n;
}
static void eigenZu(void) { if (!E.st) return; for (int k = 0; k < 10; ++k) if (E.b[k]) bilderZu(E.b[k]); fclose(E.st); E.st = NULL; memset(E.b, 0, sizeof(E.b)); E.von = 0xFFFFFFFF; }
