@.late (gba_cart_my.ld): code that came last. It runs where it is, at the end of the ROM behind everything else, so that no other
@address moves for it: what was measured with a build stays valid, and so do translations made for it.

	.pushsection .late,"ax",%progbits
	.align 2
fs_palwait:	@vbl_display, full screen is to be set up: r0 = OBAND_STATE, out: its first word, or 0: not in this vblank.
	@The colours of a frame that is not on screen yet wait in PAL_NEXT (copy_gbc_palette_75, bit 3), and that is where full screen
	@has its own data: full_enter cleared them, and dirty_map_latch took zeros for the game's colours. All that did not change again
	@stayed black, back in the normal picture, too (Pokemon Prism, 16 of 288 moments). So the next vblank, or the one after that.
	@The game can be about to convert them, too: this is the vblank interrupt. If there are new ones in each of 30 (a game that is
	@slower than real time and fades), they go where they belong first. r1 = ?
	ldr r0,[r0]
	ldrb_ r1,bg_cache_updateok
	tst r1,#8
	moveq r1,#0
	streqb_ r1,palwait
	bxeq lr
	ldrb_ r1,palwait
	add r1,r1,#1
	cmp r1,#30
	movhs r1,#0
	strb_ r1,palwait
	movlo r0,#0
	bxlo lr
	stmfd sp!,{r0,r2-r9,lr}
	ldrb_ r1,bg_cache_updateok
	bic r1,r1,#8
	strb_ r1,bg_cache_updateok
	ldr r0,=PAL_NEXT
	ldr r1,=gbc_palette2
	mov lr,#4
1:	ldmia r0!,{r2-r9}
	stmia r1!,{r2-r9}
	subs lr,lr,#1
	bne 1b
	ldmfd sp!,{r0,r2-r9,pc}
	.ltorg
	.popsection
