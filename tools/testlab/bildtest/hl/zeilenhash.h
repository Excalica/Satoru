/* je Bildzeile zwei Pruefsummen: Farben (15 Bit) und Form (Farben nach erstem Auftreten in der Zeile nummeriert) */
static uint32_t zhStamp[32768], zhNow; static uint8_t zhIndex[32768];
static void zeilenhash(FILE* f, uint32_t gb, const uint32_t* px, int stride, int w, int h) {
	uint32_t o[321] = { gb };
	for (int y = 0; y < h; ++y) {
		uint64_t a = 1469598103934665603ULL, b = a; int k = 0; ++zhNow;
		for (int x = 0; x < w; ++x) {
			uint32_t c = px[y * stride + x], q = (c >> 3 & 31) << 10 | (c >> 11 & 31) << 5 | (c >> 19 & 31);
			if (zhStamp[q] != zhNow) { zhStamp[q] = zhNow; zhIndex[q] = k++; }
			a = (a ^ q) * 1099511628211ULL; b = (b ^ zhIndex[q]) * 1099511628211ULL;
		}
		o[1 + y] = (uint32_t) (a >> 32) ^ (uint32_t) a; o[161 + y] = (uint32_t) (b >> 32) ^ (uint32_t) b;
	}
	fwrite(o, 4, 321, f);
}
