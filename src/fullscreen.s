@----------------------------------------------------------------------------
@Screen: Full. The GB screen fills the GBA's 240x160: each GB line is drawn in software
@(BG, window, sprites) into a 160x144 8-bit bitmap (GBA mode 4, page 0 at 0x06000000, 240 bytes a
@row), which BG2's affine scaling stretches to 240x160 at no cost. Expensive: only a few games keep
@full speed (the menu says so when it is switched on).
@
@ - State and tile buffers in free VRAM (FS_STATE): EWRAM costs 6-9 cycles a word here.
@ - Drawing: full_line_hook is the scanline hook while the mode is on. At the start of GB line n
@   (registers as the game left them in the HBlank before) it draws line n.
@ - Colours: pixel = 128 + palette*16 + c in GBA BG palette RAM, whose banks 8-15 hold the GB BG
@   palettes 0-7 (transfer_palette). full_vblank copies OBJ palette p to entries 4-7 of bank 8+p
@   (sprites: +4) and the BG colours to entries 8-11 (CGB BG tiles with the priority bit: +8, so
@   sprites can tell them apart).
@ - Frames drawn: every 2nd one (30 a second) while the game keeps up, every 4th while it is
@   behind (full_line_hook, line 0).
@ - Not shown: DMG BGP changes within a frame (the frame's palettes), more than two CGB BG
@   palette sets a frame (fs_render: lines after the first change use the second), OBJ palette
@   changes within a frame, changes within a line.
@ - Double buffered: lines go to the back buffer (FS_BACK/FS_BACK1, EWRAM); full_vblank copies a finished frame
@   and sets its palettes at once, and no frame is started while one waits (no tearing).
@ - The mode is on while scanlinehook is full_line_hook (a game reset sets the default one; the
@   next vblank sets it up again).
@ - The tile cache (GBA tiles and maps) is not kept up while the mode is on: its VRAM holds the
@   bitmap and this code (.vramfs, copied by full_enter). full_leave (menu) rebuilds it like a
@   state load does.
@----------------------------------------------------------------------------

	.if RESIZABLE
	.error "fullscreen.s assumes fixed XGB_VRAM"
	.endif

 FS_STATE	= 0x0600BC00	@VRAM (word access only; free while the mode is on): state, buffers
 FS_N		= 0		@line being drawn
 FS_LCDC	= 4
 FS_FLAGS	= 8		@bit 0 CGB, bit 1 SGB, bit 4 tiles 8800-97FF
 FS_SCX		= 12
 FS_WINLINE	= 16		@window's own line counter
 FS_WX0		= 20		@window's first column (-7..159)
 FS_DST		= 24		@the line in the back buffer
 FS_SEL		= 28		@sprites on the line: OAM offsets, 10 words
 FS_SKIP	= 68		@this frame is not drawn
 FS_NVIS	= 72		@sprites on the screen at line 0 (Y 1-159)
 FS_VBL		= 76		@GBA vblanks (full_vblank)
 FS_BASE	= 80		@GBA vblanks - GB frames when the game last kept up
 FS_SKIPS	= 84		@frames not drawn in a row
 FS_FINE	= 88		@fs_call_tiles: first byte of the first tile (fine scroll, 0-7)
 FS_FORCE	= 92		@nonzero: draw every frame (tests: tools/gbtest)
 FS_DFRAME	= 96		@GB frame the decision was made for (line 0 can come twice)
 FS_EPOCH	= 100		@CGB: the BG palettes changed since line 0 of the frame drawn
 FS_PAL0	= 672		@CGB BG palettes at line 0 (64 bytes)
 FS_PAL1	= 736		@and at their first change in the frame (lines from there on use
				@GBA palette banks 0-7 for the BG: a status bar with its own colours)
 FS_VIS		= 512		@their OAM offsets (40 words)
 FS_BGBUF	= FS_STATE + 128	@(free: 21 x 8 + 4; its last 8 bytes are before FS_WINBUF, which
				@fs_call_tiles uses and restores)
 FS_WINBUF	= FS_STATE + 320	@window tiles

 FS_ROW		= 240		@bitmap row length
 FS_BACK	= cgbp_state + CP_BUFS	@back buffer, 160 bytes a line (EWRAM: the per-line
				@palette and sprite buffers, idle in this mode: full_enter stops their
				@recording). full_vblank copies a finished frame to the bitmap. Their
				@headers stay out of it (cgbp_frame_end still runs at line 144):
				@lines 0 to FS_SPLIT-1 in the CGB palette buffers, the rest in the
				@sprite tables
 FS_SPLIT	= (objl_state - FS_BACK) / 160
 FS_BACK1	= objl_state + OL_SAMP
	.if (FS_BACK & 3) || (FS_BACK1 & 3)
	.error "the full screen back buffer must be word aligned"
	.endif
	.if FS_BACK1 + 160*(144 - FS_SPLIT) > objl_state + OL_SIZE
	.error "the full screen back buffer does not fit the per-line sprite state"
	.endif
 FS_READY	= 104		@a finished frame waits in the back buffer
 FS_BASECHG	= 108		@tiles, maps, OAM or palettes changed since the frame in the back
				@buffer (fs_basecheck, line 0): else lines with the same registers
				@as there are kept
 FS_DRAWN	= 112		@a line of this frame was drawn
 FS_VCHG	= 116		@tiles changed (flush_recent_tiles, lcd.s)
 FS_BFRAME	= 120		@GB frame fs_basecheck ran for (line 0 can come twice)
 FS_VCHG_ADDR	= FS_STATE + FS_VCHG
 FS_X		= 0x06008800	@more state in page 0's lines 144-159 (never shown): per line the
 FS_LREG	= FS_X		@registers it was drawn with (2 words), the OAM and the palettes
 FS_OAMC	= FS_X + 1152	@of the frame in the back buffer
 FS_PALC	= FS_X + 1312
 FS_CBG		= FS_X + 1448	@tile row caches (fs_call_tiles), BG and window: 32 tiles x 2
 FS_CWIN	= FS_CBG + 264	@words (address and flips, colour base), key at -8 (map row and
				@tile addressing, FS_GEN)
 FS_GEN		= 124		@maps written: the tile row caches are stale
 FS_SMASK	= FS_CWIN + 264	@sprites on each line (fs_render, line 0): 144 x 2 words

	.global full_line_hook
	global_func full_leave

@----------------------------------------------------------------------------
	.pushsection .vramfs, "ax", %progbits
@----------------------------------------------------------------------------
	.align 2
fs_tab:		@GB tile row byte -> 8 pixels (0/1), one byte each, leftmost first
	.set fsb,0
	.rept 256
	.word ((fsb>>7)&1) | (((fsb>>6)&1)<<8) | (((fsb>>5)&1)<<16) | (((fsb>>4)&1)<<24)
	.word ((fsb>>3)&1) | (((fsb>>2)&1)<<8) | (((fsb>>1)&1)<<16) | ((fsb&1)<<24)
	.set fsb,fsb+1
	.endr
fs_tabr:	@the same, horizontally flipped (fs_tab + 2048)
	.set fsb,0
	.rept 256
	.word (fsb&1) | (((fsb>>1)&1)<<8) | (((fsb>>2)&1)<<16) | (((fsb>>3)&1)<<24)
	.word ((fsb>>4)&1) | (((fsb>>5)&1)<<8) | (((fsb>>6)&1)<<16) | (((fsb>>7)&1)<<24)
	.set fsb,fsb+1
	.endr

fs_attrbase:	@BG attribute byte -> colour base of its 4 pixels: 128 + palette*16, +8 with the
	@priority bit (fs_tab + 4096)
	.set fsb,0
	.rept 256
	.word (0x80 | ((fsb&7)<<4) | ((fsb&0x80)>>4)) * 0x01010101
	.set fsb,fsb+1
	.endr

@----------------------------------------------------------------------------
full_line_hook:	@scanline hook: draw the line that starts now. r0-r2,r12 free
@----------------------------------------------------------------------------
	ldrb_ r1,scanline
	cmp r1,#144
	bhs 9f
	tst cycles,#CYC_LCD_ENABLED
	beq 9f
	ldr r12,=FS_STATE
	cmp r1,#0
	bne 1f
	ldr_ r0,frame			@once a GB frame (LY reads 0 early in line 153 too)
	ldr r2,[r12,#FS_DFRAME]
	cmp r0,r2
	beq 1f
	str r0,[r12,#FS_DFRAME]
	@line 0: draw this frame? Auto (fs_rate 0, ui.c): every 2nd one while the game keeps up
	@with real time (GBA vblanks - GB frames not above the last low), every 4th while it is
	@behind (frame skip). Else every fs_rate-th
	stmfd sp!,{r3}
	ldr r0,[r12,#FS_VBL]
	ldr_ r2,frame
	sub r0,r0,r2
	ldr r2,[r12,#FS_BASE]
	subs r3,r0,r2			@frames behind
	strle r0,[r12,#FS_BASE]
	movle r3,#0
	cmp r3,#8			@far behind (the game is too slow even without drawing):
	subgt r2,r0,#8			@keep the lag at 8
	strgt r2,[r12,#FS_BASE]
	ldr_ r2,frame			@a frame of lag forgiven every 32 GB frames: a game that
	tst r2,#31			@keeps up again (it never runs ahead to catch up) is drawn
	bne 4f				@more often again
	cmp r3,#0
	ldrgt r2,[r12,#FS_BASE]
	addgt r2,r2,#1
	strgt r2,[r12,#FS_BASE]
4:
	ldr r2,[r12,#FS_READY]		@the last frame drawn is not on screen yet: not this one
	cmp r2,#0
	movne r0,#1
	bne 6f
	ldr r2,=fs_rate
	ldrb r2,[r2]
	subs r2,r2,#1			@frames skipped between two drawn
	movpl r3,r2
	bpl 5f
	cmp r3,#1			@auto, keeping up (1 frame of lag is the vblank and line 0
	movgt r3,#3			@not coming at the same time): draw every 2nd frame (30 per
	movle r3,#1			@second), behind: every 4th
5:	ldr r2,[r12,#FS_FORCE]
	cmp r2,#0
	movne r3,#0
	ldr r2,[r12,#FS_SKIPS]
	cmp r2,r3
	movhs r2,#0			@draw
	movhs r0,#0
	addlo r2,r2,#1			@skip
	movlo r0,#1
	str r2,[r12,#FS_SKIPS]
6:	str r0,[r12,#FS_SKIP]
	ldmfd sp!,{r3}
1:	ldr r0,[r12,#FS_SKIP]
	cmp r0,#0
	bne 9f
	stmfd sp!,{r3-r9,r11,lr}
	bl fs_render
	ldmfd sp!,{r3-r9,r11,lr}
9:	ldr pc,=default_scanlinehook

@----------------------------------------------------------------------------
fs_render:	@in: r1 = line (0-143). Uses r0-r9,r11,r12
@----------------------------------------------------------------------------
	stmfd sp!,{lr}
	ldr r12,=FS_STATE
	ldrb_ r9,lcdctrl
	ldrb_ r0,gbcmode
	ldrb_ r2,sgbmode
	mov r5,#0
	cmp r0,#0
	movne r5,#1			@CGB
	bne 0f
	cmp r2,#0
	movne r5,#2			@SGB
0:
	tst r9,#0x10
	orreq r5,r5,#0x10
	str r1,[r12,#FS_N]
	str r9,[r12,#FS_LCDC]
	str r5,[r12,#FS_FLAGS]
	add r2,r1,r1,lsl#2		@line * 160
	mov r2,r2,lsl#5
	ldr r0,=FS_BACK
	cmp r1,#FS_SPLIT
	ldrge r0,=FS_BACK1 - FS_SPLIT*160
	add r2,r2,r0
	str r2,[r12,#FS_DST]
	cmp r1,#0
	moveq r0,#0
	streq r0,[r12,#FS_WINLINE]
	@window on this line? FS_WX0 = its first column (-7..159), else 160
	mov r7,#160
	tst r9,#0x20
	beq 7f
	tst r5,#1
	tsteq r9,#1
	beq 7f
	ldrb_ r0,windowY
	cmp r1,r0
	blo 7f
	ldrb_ r0,windowX
	cmp r0,#166
	subls r7,r0,#7
7:	str r7,[r12,#FS_WX0]
	cmp r1,#0			@line 0: what changed since the frame in the back buffer
	bleq fs_basecheck
	ldr r12,=FS_STATE
	ldr r1,[r12,#FS_N]
	ldr r9,[r12,#FS_LCDC]
	ldr r7,[r12,#FS_WX0]
	ldrb_ r0,scrollX		@this line as drawn there (nothing else changed): keep it
	ldrb_ r2,scrollY
	orr r3,r9,r0,lsl#8
	orr r3,r3,r2,lsl#16
	ldr r4,[r12,#FS_WINLINE]
	and r0,r7,#0xFF
	orr r4,r0,r4,lsl#8
	ldr r2,=FS_LREG
	add r2,r2,r1,lsl#3
	ldr r0,[r12,#FS_BASECHG]
	cmp r0,#0
	ldmeqia r2,{r0,r6}
	cmpeq r0,r3
	cmpeq r6,r4
	stmneia r2,{r3,r4}
	bne 7f
	cmp r7,#160			@kept: the window's line counter as if drawn
	ldrlt r0,[r12,#FS_WINLINE]
	addlt r0,r0,#1
	strlt r0,[r12,#FS_WINLINE]
	b fs_done
7:	mov r0,#1
	str r0,[r12,#FS_DRAWN]
	ldr r5,[r12,#FS_FLAGS]

	@--- BG, as far as the window leaves it visible
	tst r5,#1
	tsteq r9,#1
	beq 5f				@DMG with the BG off: colour 0
	cmp r7,#0
	ble 6f				@all window
	ldrb_ r0,scrollY
	add r0,r0,r1
	and r0,r0,#0xFF
	and r4,r0,#7
	mov r4,r4,lsl#1			@tile row offset
	mov r0,r0,lsr#3
	ldr r2,=XGB_VRAM+0x1800
	tst r9,#0x08
	addne r2,r2,#0x400
	add r0,r2,r0,lsl#5		@map row
	ldrb_ r1,scrollX
	and r3,r1,#7			@fine scroll
	str r3,[r12,#FS_FINE]
	add r2,r7,#3
	mov r2,r2,lsr#2			@words up to the window, straight into the line
	ldr r3,[r12,#FS_DST]
	mov r1,r1,lsr#3
	ldr r6,=0x80808080
	ldr r7,=FS_CBG
	bl fs_call_tiles
	b 6f
5:	ldr r2,[r12,#FS_DST]
	ldr r0,=0x80808080
	mov r3,#40
0:	str r0,[r2],#4
	subs r3,r3,#1
	bne 0b
6:
	@--- window
	ldr r12,=FS_STATE
	ldr r9,[r12,#FS_LCDC]
	ldr r5,[r12,#FS_FLAGS]
	ldr r0,[r12,#FS_WX0]
	cmp r0,#160
	bge 8f
	ldr r7,[r12,#FS_WINLINE]
	add r1,r7,#1
	str r1,[r12,#FS_WINLINE]
	and r4,r7,#7
	mov r4,r4,lsl#1
	mov r7,r7,lsr#3
	and r7,r7,#31
	ldr r2,=XGB_VRAM+0x1800
	tst r9,#0x40
	addne r2,r2,#0x400
	add r0,r2,r7,lsl#5
	ldr r2,[r12,#FS_WX0]
	rsb r2,r2,#167
	mov r2,r2,lsr#3			@tiles to draw: 2 words each
	mov r2,r2,lsl#1
	mov r1,#0
	str r1,[r12,#FS_FINE]
	ldr r3,=FS_WINBUF
	ldr r6,=0x90909090		@DMG: the window's own palette (1)
	ldr r7,=FS_CWIN
	bl fs_call_tiles
	mov r0,#0			@a word after the tiles (read by fs_funnel)
	str r0,[r3]
	@onto the line from column max(x0,0), word by word: the first word keeps the BG bytes
	@before x0, the last may run into the unused columns past 160
	ldr r12,=FS_STATE
	ldr r0,[r12,#FS_WX0]
	ldr r2,[r12,#FS_DST]
	movs r4,r0
	movmi r4,#0			@first column
	and r6,r4,#3			@BG bytes kept in the first word
	bic r4,r4,#3
	add r2,r2,r4			@first word
	ldr r7,[r2]
	ldr r1,=FS_WINBUF
	add r1,r1,r4
	sub r1,r1,r0			@window byte for it (at most 3 before WINBUF: BGBUF's end)
	and r0,r1,#3
	bic r1,r1,#3
	rsb r3,r4,#163
	mov r3,r3,lsr#2
	stmfd sp!,{r2,r6,r7}
	bl fs_funnel
	ldmfd sp!,{r2,r6,r7}
	cmp r6,#0
	beq 8f
	ldr r0,[r2]
	mov r6,r6,lsl#3
	mvn r1,#0
	mov r1,r1,lsl r6		@the window's bytes
	and r0,r0,r1
	bic r7,r7,r1
	orr r0,r0,r7
	str r0,[r2]
8:
	@--- CGB: BG palettes changed since line 0? Then this line's BG uses banks 0-7, filled
	@with the changed palettes (FS_PAL1) by full_vblank (two sets a frame: enough for a
	@status bar with its own colours)
	ldr r12,=FS_STATE
	ldr r5,[r12,#FS_FLAGS]
	tst r5,#1
	beq 9f
	ldr r1,[r12,#FS_N]
	ldr r0,=gbc_palette
	cmp r1,#0
	bne 1f
	add r2,r12,#FS_PAL0		@line 0: the palettes to compare with
	ldmia r0!,{r3-r7,r9}
	stmia r2!,{r3-r7,r9}
	ldmia r0!,{r3-r7,r9}
	stmia r2!,{r3-r7,r9}
	ldmia r0!,{r3-r6}
	stmia r2!,{r3-r6}
	mov r0,#0
	str r0,[r12,#FS_EPOCH]
	b 9f
1:	ldr r3,[r12,#FS_EPOCH]
	cmp r3,#0
	bne 3f
	add r2,r12,#FS_PAL0
	mov r3,#16
2:	ldr r4,[r0],#4
	ldr r6,[r2],#4
	cmp r4,r6
	bne 4f
	subs r3,r3,#1
	bne 2b
	b 9f
4:	ldr r0,=gbc_palette		@changed: keep them
	add r2,r12,#FS_PAL1
	ldmia r0!,{r3-r7,r9}
	stmia r2!,{r3-r7,r9}
	ldmia r0!,{r3-r7,r9}
	stmia r2!,{r3-r7,r9}
	ldmia r0!,{r3-r6}
	stmia r2!,{r3-r6}
	mov r0,#1
	str r0,[r12,#FS_EPOCH]
3:	ldr r2,[r12,#FS_DST]		@BG colours 128+ -> 0+
	ldr r1,=0x80808080
	mov r3,#40
5:	ldr r0,[r2]
	eor r0,r0,r1
	str r0,[r2],#4
	subs r3,r3,#1
	bne 5b
9:
	@--- sprites
	ldr r12,=FS_STATE
	ldr r9,[r12,#FS_LCDC]
	tst r9,#2
	beq 4f
	ldrb_ r0,gboamdirty		@the OAM the game sees (as OAM_R_rom)
	tst r0,#0x80
	ldr_ r6,gb_oam_buffer_writing
	beq 0f
	ldr_ r6,gb_oam_buffer_screen
0:	ldr r11,[r12,#FS_N]
	tst r9,#4
	moveq r7,#8
	movne r7,#16
	cmp r11,#0			@line 0: which sprites are on which line (FS_SMASK: 2 words a
	bne 0f				@line, bit = OAM entry), so a line only reads its own
	ldr r2,=FS_SMASK
	mov r0,#0
	mov r3,#288
1:	str r0,[r2],#4
	subs r3,r3,#1
	bne 1b
	mov r5,#0
1:	ldrb r0,[r6,r5]			@Y
	subs r0,r0,#16			@top
	add r1,r0,r7			@bottom
	cmp r1,#0
	ble 3f
	cmp r0,#144
	bge 3f
	cmp r0,#0
	movlt r0,#0
	cmp r1,#144
	movgt r1,#144
	mov r8,r5,lsr#2			@OAM entry
	ldr r2,=FS_SMASK
	add r2,r2,r0,lsl#3
	cmp r8,#32
	addhs r2,r2,#4
	and r8,r8,#31
	mov r3,#1
	mov r8,r3,lsl r8
	sub r1,r1,r0
2:	ldr r3,[r2]
	orr r3,r3,r8
	str r3,[r2],#8
	subs r1,r1,#1
	bne 2b
3:	add r5,r5,#4
	cmp r5,#160
	bne 1b
0:	ldr r2,=FS_SMASK		@this line's sprites, at most 10 in OAM order
	add r2,r2,r11,lsl#3
	ldr r8,[r2]			@OAM 0-31
	ldr r2,[r2,#4]			@OAM 32-39
	add r3,r12,#FS_SEL
	mov r4,#0
	mov r5,#0
	mov r0,#2
6:	cmp r8,#0
	beq 7f
	movs r8,r8,lsr#1
	strcs r5,[r3,r4,lsl#2]
	addcs r4,r4,#1
	add r5,r5,#4
	cmp r4,#10
	bne 6b
	b 2f
7:	subs r0,r0,#1
	beq 2f
	mov r8,r2
	mov r5,#128
	b 6b
2:	cmp r4,#0
	beq 4f
	ldr r0,[r12,#FS_FLAGS]
	tst r0,#1
	bne 3f
	@DMG: the sprite with the smaller X wins, then the lower OAM entry: sort by X (stable)
	mov r5,#1
0:	cmp r5,r4
	bhs 3f
	ldr r0,[r3,r5,lsl#2]		@entry
	add r1,r6,r0
	ldrb r1,[r1,#1]			@its X
	mov r2,r5
1:	subs r2,r2,#1
	bmi 2f
	ldr r8,[r3,r2,lsl#2]
	add lr,r6,r8
	ldrb lr,[lr,#1]
	cmp lr,r1
	bls 2f
	add lr,r2,#1
	str r8,[r3,lr,lsl#2]
	b 1b
2:	add r2,r2,#1
	str r0,[r3,r2,lsl#2]
	add r5,r5,#1
	b 0b
3:	@draw the lowest priority first
	subs r4,r4,#1
	bmi 4f
	ldr r0,[r3,r4,lsl#2]
	add r0,r6,r0
	bl fs_sprite
	b 3b
4:
fs_done:
	ldr r12,=FS_STATE		@the last line: the frame is ready for full_vblank (if a
	ldr r0,[r12,#FS_N]		@line of it was drawn)
	cmp r0,#143
	ldreq r0,[r12,#FS_DRAWN]
	cmpeq r0,#1
	streq r0,[r12,#FS_READY]
	ldmfd sp!,{pc}

@----------------------------------------------------------------------------
fs_basecheck:	@line 0: FS_BASECHG = tiles or maps written (their dirty bits, which this
	@mode clears itself, or tiles noted by flush_recent_tiles), OAM or palettes changed since
	@the frame in the back buffer. Keeps their copies. Uses r0-r9,r11,r12
@----------------------------------------------------------------------------
	stmfd sp!,{lr}
	ldr r12,=FS_STATE
	ldr_ r0,frame
	ldr r1,[r12,#FS_BFRAME]
	cmp r0,r1
	ldmeqfd sp!,{pc}
	str r0,[r12,#FS_BFRAME]
	mov r0,#0
	str r0,[r12,#FS_DRAWN]
	ldr r11,[r12,#FS_VCHG]
	str r0,[r12,#FS_VCHG]
	ldr r1,=RECENT_TILENUM
	ldr r2,[r1]
	orr r11,r11,r2
	str r0,[r1]
	ldr r1,=DIRTY_TILE_BITS		@48 bytes, then dirty_map_words (64): equates.h
	mov r3,#12
0:	ldr r2,[r1]
	orr r11,r11,r2
	str r0,[r1],#4
	subs r3,r3,#1
	bne 0b
	ldr r1,=VRAM_chr_lastAddr	@VRAM_chr marks a tile again only after this is reset
	mov r2,#0xFF			@(as GetNextTileAndLength_dirty_first does)
	strb r2,[r1]
	ldr r1,=dirty_map_words		@(maps written: the tile row caches are stale)
	mov r3,#16
	mov r6,#0
0:	ldr r2,[r1]
	orr r6,r6,r2
	str r0,[r1],#4
	subs r3,r3,#1
	bne 0b
	orr r11,r11,r6
	cmp r6,#0
	ldrne r1,[r12,#FS_GEN]
	addne r1,r1,#1
	strne r1,[r12,#FS_GEN]
	ldrb_ r0,gboamdirty		@OAM (the one the game sees, as fs_render)
	tst r0,#0x80
	ldr_ r1,gb_oam_buffer_writing
	beq 0f
	ldr_ r1,gb_oam_buffer_screen
0:	ldr r2,=FS_OAMC
	mov r3,#40
	bl fs_cmpcopy
	ldr r1,=gbc_palette		@palettes (DMG and SGB ones too)
	ldr r2,=FS_PALC
	mov r3,#32
	bl fs_cmpcopy
	str r11,[r12,#FS_BASECHG]
	ldmfd sp!,{pc}
fs_cmpcopy:	@r3 words at r1 vs r2, copied there; r11 |= the differences
1:	ldr r4,[r1],#4
	ldr r5,[r2]
	eor r5,r5,r4
	orr r11,r11,r5
	str r4,[r2],#4
	subs r3,r3,#1
	bne 1b
	bx lr

@----------------------------------------------------------------------------
fs_call_tiles:	@a row of tiles. in: r0 = map row, r1 = first column, r2 = words out, r3 = out,
	@r4 = row offset in the tile (0-14), r5 = FS_FLAGS, r6 = DMG colour base (4 bytes), r7 =
	@its tile row cache (FS_CBG/FS_CWIN), FS_FINE = the first byte of the first tile (0-7).
	@Out: r3 = past the words. Uses r0-r9,r11,r12
	@The cache holds each tile of the map row as its address (VRAM bank included, bit 31 H
	@flip, bit 30 V flip: then the address of its last row) and colour base, made again
	@when the map row, the tile addressing or the maps (FS_GEN) change: the 8 lines of a
	@tile row only read their pixels (fs_tiles_line, IWRAM).
@----------------------------------------------------------------------------
	stmfd sp!,{r10,lr}
	ldr r12,=FS_STATE
	ldr r8,[r12,#FS_GEN]
	and r9,r5,#0x10
	orr r9,r0,r9,lsr#4		@map row | 8800 addressing
	ldmdb r7,{r10,r11}
	cmp r10,r9
	cmpeq r11,r8
	beq 2f
	str r9,[r7,#-8]			@new key
	str r8,[r7,#-4]
	@make the cache: 32 tiles
	stmfd sp!,{r1-r4}
	tst r5,#0x10
	movne r2,#0x80
	moveq r2,#0
	ldr r12,=XGB_VRAM
	add r3,r0,#0x2000		@attributes
	ldr r11,=fs_attrbase
	mov r1,#0
1:	ldrb r8,[r0,r1]
	eor r8,r8,r2
	add r8,r8,r2			@8800 addressing: 0-127 are tiles 256-383
	add r8,r12,r8,lsl#4
	mov r9,r6
	tst r5,#3
	beq 0f
	ldrb r10,[r3,r1]		@CGB/SGB: attributes (SGB: palettes in bank 1, sgbattr.c)
	tst r10,#0x08
	addne r8,r8,#0x2000		@VRAM bank 1
	tst r10,#0x20
	orrne r8,r8,#0x80000000		@H flip
	tst r10,#0x40
	orrne r8,r8,#0x40000000		@V flip: the address of its last row
	addne r8,r8,#14
	ldr r9,[r11,r10,lsl#2]		@colour base
0:	add r10,r7,r1,lsl#3
	stmia r10,{r8,r9}
	add r1,r1,#1
	cmp r1,#32
	bne 1b
	ldmfd sp!,{r1-r4}
2:	b_long fs_tiles_line

	.pushsection .iwram.3, "ax", %progbits	@the renderer's inner loop: twice as fast as from VRAM
fs_tiles_line:	@fs_call_tiles from its cache, shifted by FS_FINE bytes as it goes: each tile's
	@8 bytes make 2 words out of the last word and them. The first 1-2 words (before the
	@first byte wanted) go to the 2 words before the output, which are restored
	ldr r12,=FS_STATE
	ldr r6,[r12,#FS_FINE]
	add r10,r3,r2,lsl#2		@end of the output
	ldmdb r3,{r0,r8}		@the 2 words before it, and where they go back
	sub r9,r3,#8
	stmfd sp!,{r0,r8,r9}
	mov r5,r6,lsr#2
	add r5,r5,#1
	sub r3,r3,r5,lsl#2		@1 word (fine 0-3) or 2 words (4-7) before it
	and r6,r6,#3
	mov r5,r6,lsl#3			@right shift (bits)
	rsb r6,r5,#32			@left shift (32: none, the word is 0)
	ldr r12,=fs_tab
1:	and r8,r1,#31
	add r8,r7,r8,lsl#3
	ldmia r8,{r8,r11}		@address and flips, colour base
	bic r9,r8,#0xC0000000
	tst r8,#0x40000000
	addeq r9,r9,r4
	subne r9,r9,r4			@V flip: up from the last row
	ldrh r9,[r9]
	tst r8,#0x80000000
	moveq lr,r12
	addne lr,r12,#2048
	and r8,r9,#0xFF
	mov r9,r9,lsr#8
	add r8,lr,r8,lsl#3
	add r9,lr,r9,lsl#3
	ldmia r8,{r0,r8}
	ldmia r9,{r9,lr}
	orr r0,r0,r9,lsl#1
	orr r8,r8,lr,lsl#1
	add r0,r0,r11			@the tile's 8 bytes: r0, r8
	add r8,r8,r11
	mov r9,r2,lsr r5		@the last word and the first
	orr r9,r9,r0,lsl r6
	str r9,[r3],#4
	cmp r3,r10
	beq 2f
	mov r9,r0,lsr r5		@the first and the second
	orr r9,r9,r8,lsl r6
	str r9,[r3],#4
	mov r2,r8
	add r1,r1,#1
	cmp r3,r10
	bne 1b
2:	ldmfd sp!,{r0,r8,r9}
	stmia r9,{r0,r8}
	ldmfd sp!,{r10,pc}
	.ltorg
	.popsection

@----------------------------------------------------------------------------
fs_funnel:	@r3 words to r2 from byte r0 (0-7) of the words at r1. Uses r4,r5,r12
@----------------------------------------------------------------------------
	bic r12,r0,#3
	add r1,r1,r12
	ands r0,r0,#3
	beq 2f
	mov r0,r0,lsl#3
	rsb r12,r0,#32
	ldr r4,[r1],#4
1:	ldr r5,[r1],#4
	mov r4,r4,lsr r0
	orr r4,r4,r5,lsl r12
	str r4,[r2],#4
	mov r4,r5
	subs r3,r3,#1
	bne 1b
	bx lr
2:	ldr r4,[r1],#4
	str r4,[r2],#4
	subs r3,r3,#1
	bne 2b
	bx lr

@----------------------------------------------------------------------------
fs_sprite:	@one sprite on the line. in: r0 = its OAM entry. Uses r0-r2,r12
@----------------------------------------------------------------------------
	stmfd sp!,{r3-r7,r9,r11,lr}
	ldr r12,=FS_STATE
	ldr r11,[r12,#FS_N]
	ldr r9,[r12,#FS_LCDC]
	ldr r7,[r12,#FS_FLAGS]
	ldrb r1,[r0]			@Y
	ldrb r2,[r0,#2]			@tile
	ldrb r3,[r0,#3]			@attributes
	ldrb r4,[r0,#1]			@X
	@palette -> r5 = colour base
	tst r7,#1
	andne r5,r3,#7			@CGB
	bne 5f
	mov r5,r3,lsr#4
	and r5,r5,#1			@OBP0/OBP1
	tst r7,#2
	beq 5f
	sub r12,r1,#12			@SGB: palette 2n/2n+1 of the cell under the centre
	tst r9,#4			@(as sgb_attr_sprites)
	addne r12,r12,#4
	cmp r12,#0
	movlt r12,#0
	cmp r12,#143
	movgt r12,#143
	mov r12,r12,lsr#3
	add r12,r12,r12,lsl#2
	mov r12,r12,lsl#2
	subs lr,r4,#4
	movlt lr,#0
	cmp lr,#159
	movgt lr,#159
	add r12,r12,lr,lsr#3
	ldr lr,=SGB_ATTRIBUTES
	ldrb r12,[lr,r12]
	add r5,r5,r12,lsl#1
5:	mov r5,r5,lsl#4
	add r5,r5,#0x84
	@the row
	sub r1,r11,r1
	add r1,r1,#16
	tst r9,#4
	moveq r6,#8
	movne r6,#16
	tst r3,#0x40
	rsbne r1,r1,r6
	subne r1,r1,#1
	tst r9,#4
	bicne r2,r2,#1
	addne r2,r2,r1,lsr#3
	and r1,r1,#7
	ldr r6,=XGB_VRAM
	add r6,r6,r2,lsl#4
	tst r7,#1
	tstne r3,#8
	addne r6,r6,#0x2000
	add r6,r6,r1,lsl#1
	ldrh r6,[r6]
	ldr lr,=fs_tab
	tst r3,#0x20
	addne lr,lr,#2048
	and r2,r6,#0xFF
	mov r6,r6,lsr#8
	add r2,lr,r2,lsl#3
	add r6,lr,r6,lsl#3
	ldmia r2,{r2,r11}
	ldmia r6,{r6,lr}
	orr r2,r2,r6,lsl#1		@pixels 0-3
	orr r11,r11,lr,lsl#1		@pixels 4-7
	ldr r6,=FS_STATE
	ldr r6,[r6,#FS_DST]
	sub r4,r4,#8			@screen X of pixel 0
	mov r0,#8
6:	ands lr,r2,#0xFF
	beq 8f
	cmp r4,#160
	bhs 8f
	ldrb r12,[r6,r4]
	tst r7,#1
	beq 7f
	tst r9,#1			@CGB: master priority off, sprites on top
	beq 9f
	tst r12,#4			@another sprite's pixel
	bne 9f
	tst r12,#3			@BG colour 0
	beq 9f
	tst r3,#0x80
	bne 8f
	tst r12,#8
	bne 8f
	b 9f
7:	tst r3,#0x80			@DMG: behind BG colours 1-3
	beq 9f
	tst r12,#4
	bne 9f
	tst r12,#3
	bne 8f
9:	add lr,lr,r5			@VRAM takes no byte writes: the halfword with it
	bic r1,r4,#1
	ldrh r12,[r6,r1]
	tst r4,#1
	andeq r12,r12,#0xFF00
	orreq r12,r12,lr
	andne r12,r12,#0xFF
	orrne r12,r12,lr,lsl#8
	strh r12,[r6,r1]
8:	add r4,r4,#1
	subs r0,r0,#1
	beq 0f
	cmp r0,#4
	moveq r2,r11
	movne r2,r2,lsr#8
	b 6b
0:	ldmfd sp!,{r3-r7,r9,r11,pc}
	.ltorg
	.popsection

@----------------------------------------------------------------------------
	.pushsection .text
@----------------------------------------------------------------------------
vbl_display:	@vblank: the display, normal or full screen
	stmfd sp!,{lr}
	ldr r0,=stretchmode
	ldrb r0,[r0]
	cmp r0,#2
	bne 1f
	ldrb_ r1,_ui_border_visible
	tst r1,#1
	bne 1f
	ldr_ r0,scanlinehook		@set up (renderer in VRAM, hook on)? A game reset
	ldr r1,=full_line_hook		@unhooks it: then again
	cmp r0,r1
	blne full_enter
	bl full_vblank
	ldmfd sp!,{pc}
1:	bl_long display_frame
	bl_long display_sprites_lines
	bl_long consume_recent_tiles
	bl_long consume_dirty_tiles
	bl_long force_ui_at_top
	ldmfd sp!,{pc}

full_enter:	@renderer to VRAM, bitmap cleared, hook on (vblank)
	stmfd sp!,{r4,lr}
	ldr r0,=__vramfs_start
	ldr r1,=__vramfs_lma
	ldr r2,=__vramfs_end
	sub r2,r2,r0
	bl_long memcpy32
	mov r0,#0x06000000
	mov r1,#0
	ldr r2,=FS_ROW*160
	bl_long memset32
	bl_long bgp_reset		@per-line palettes and sprites off (unhooks objl)
	ldr r0,=objl_learning		@their state's EWRAM holds the back buffer: no learning of
	ldr r1,=OBJL_LEARN_OFF		@per-line sprites, no recording of per-line CGB palettes
	str r1,[r0]			@(FF69 straight to FF69_W_write; DMG: FF47_W_ skips
	ldr r0,=io_write_tbl		@bgp_record)
	ldr r1,=FF69_W_write
	str r1,[r0,#0x69*4]
	ldr r1,=FS_STATE
	mov r0,#0
	str r0,[r1,#FS_READY]
	mov r0,#1			@the back buffer holds nothing yet: draw everything
	str r0,[r1,#FS_VCHG]
	ldr r0,=full_line_hook
	str_ r0,scanlinehook
	ldmfd sp!,{r4,pc}

full_vblank:	@a finished frame to the bitmap with its palettes; display registers
	stmfd sp!,{lr}
	ldr r1,=FS_STATE+FS_VBL
	ldr r0,[r1]
	add r0,r0,#1
	str r0,[r1]
	ldr r12,=FS_STATE		@a finished frame in the back buffer? Then it and its
	ldr r0,[r12,#FS_READY]		@palettes go on screen together (no tearing)
	cmp r0,#0
	beq 3f
	bl_long transfer_palette_
	ldr r0,=AGB_PALETTE+0x100	@bank 8+p: OBJ palette p at 4-7, BG colours again at 8-11
	mov r3,#8
1:	ldr r1,[r0,#0x100]
	ldr r2,[r0,#0x104]
	str r1,[r0,#8]
	str r2,[r0,#12]
	ldmia r0,{r1,r2}
	str r1,[r0,#16]
	str r2,[r0,#20]
	add r0,r0,#32
	subs r3,r3,#1
	bne 1b
	ldr r12,=FS_STATE		@CGB with two BG palette sets (fs_render): both as the
	ldr r0,[r12,#FS_EPOCH]		@game wrote them (no gamma), the first in banks 8-15, the
	cmp r0,#0			@second in banks 0-7 (entries 0-3, and 8-11 for tiles over
	beq 4f				@sprites)
	add r1,r12,#FS_PAL0
	ldr r0,=AGB_PALETTE+0x100
	bl fs_palset
	ldr r12,=FS_STATE
	add r1,r12,#FS_PAL1
	ldr r0,=AGB_PALETTE
	bl fs_palset
4:	ldr r12,=FS_STATE		@the frame: 144 lines of 160 bytes to the bitmap (240 a line),
	mov r0,#0			@top first: ahead of the display if it runs past vblank. By
	str r0,[r12,#FS_READY]		@the CPU, so sound DMA keeps running
	stmfd sp!,{r4-r11}
	ldr r0,=FS_BACK
	mov r1,#0x06000000
	mov r2,#144
1:	.rept 5
	ldmia r0!,{r3-r10}
	stmia r1!,{r3-r10}
	.endr
	add r1,r1,#FS_ROW-160
	subs r2,r2,#1
	beq 2f
	cmp r2,#144-FS_SPLIT
	ldreq r0,=FS_BACK1
	b 1b
2:
	ldmfd sp!,{r4-r11}
3:	mov r2,#REG_BASE
	mov r1,#0
	strh r1,[r2,#REG_DM0CNT_H]	@no per-line DMAs (do_gba_hdma is not armed)
	strh r1,[r2,#0xC6]
	strh r1,[r2,#0xD2]
	strh r1,[r2,#REG_DM3CNT_H]
	ldrb r1,[r2,#REG_IE]
	bic r1,r1,#2			@no HBlank palette changes
	strb r1,[r2,#REG_IE]
	mov r1,#0x08			@vblank interrupt only
	strh r1,[r2,#REG_DISPSTAT]
	ldr r1,=0x0404			@mode 4, BG2
	strh r1,[r2,#REG_DISPCNT]
	mov r1,#0
	strh r1,[r2,#REG_BG2CNT]
	strh r1,[r2,#0x22]		@BG2PB
	strh r1,[r2,#0x24]		@BG2PC
	str r1,[r2,#0x28]		@BG2X
	str r1,[r2,#0x2C]		@BG2Y
	strh r1,[r2,#REG_BLDMOD]
	mov r1,#171			@160 -> 240 columns (256/171)
	strh r1,[r2,#0x20]		@BG2PA
	mov r1,#231			@144 -> 160 lines
	strh r1,[r2,#0x26]		@BG2PD
	ldmfd sp!,{pc}

fs_palset:	@8 CGB palettes at r1 to the 8 palette banks at r0 (entries 0-3 and 8-11)
	mov r3,#8
1:	ldmia r1!,{r2,r12}
	str r2,[r0]
	str r12,[r0,#4]
	str r2,[r0,#16]
	str r12,[r0,#20]
	add r0,r0,#32
	subs r3,r3,#1
	bne 1b
	bx lr
	.ltorg

full_leave:	@void full_leave(void), ui.c (menu): back to the tile cache, rebuilt like a state load
	stmfd sp!,{r3-r11,lr}
	ldr r10,=GLOBAL_PTR_BASE
	ldr_ r0,scanlinehook
	ldr r1,=full_line_hook
	cmp r0,r1
	bne 9f
	ldr r1,=default_scanlinehook
	str_ r1,scanlinehook
	mov r1,#0xFFFFFFFF
	ldr r0,=DIRTY_TILE_BITS
	mov r2,#48
	bl_long memset32
	ldr r0,=dirty_map_words
	mov r2,#64
	bl_long memset32
	mov r1,#0
	ldr r0,=vram_packets_incoming
	mov r2,#128
	bl_long memset32
	ldr r0,=vram_packets_registered_bank0
	mov r2,#128
	bl_long memset32
	ldr r0,=vram_packets_registered_bank1
	mov r2,#128
	bl_long memset32
	ldr r0,=vram_packets_dirty
	mov r2,#132
	bl_long memset32
	ldr r0,=RECENT_TILENUM
	str r1,[r0]
	strb_ r1,consume_buffer
	bl_long bgp_reset		@per-line palettes back (and their state cleared: it held the
	bl_long copy_gbc_palette	@back buffer)
	bl_long transfer_palette
	bl_long display_sprites
	mov r0,#1			@banks 0-7 may hold BG palettes (fs_palset): the SGB
	strb_ r0,update_border_palette	@border's and the menu font's back
	bl_long transfer_palette
	bl_long render_dirty_tiles	@these destroy r10
	bl_long render_dirty_bg
	ldr r0,=loadfontpal
	mov lr,pc
	bx r0
9:	ldmfd sp!,{r3-r11,lr}
	bx lr
	.ltorg
	.popsection
