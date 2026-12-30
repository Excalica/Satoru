@Satoru as a plugin, with the game behind it: the SimpleLight kernel for the EZ-Flash Omega damages games of 4MB when it loads
@them, and most of those show a white screen. It writes Pogoshell's arguments (88 bytes) at the next 32KB behind the game and counts
@in pages of 4MB for them, where EZ-Flash's own kernel has pages of 8MB (their sources, LoadEMU2PSRAM). If the cart knows only the
@latter, they end up 4MB too low, in the first 32KB of a game of 4MB (worked out and rebuilt in an emulator, not seen on a cart yet).
@The builds with PLUGIN_CHECK are as long as it takes (plugin_pad, gba_cart_my.ld) for that place to be $7FA4, where most of the games
@are empty: the same filler before and behind the 88 bytes. Then nothing is lost, and the game runs. Else the player is told.
@The last thing in .late: no address moves for it.
#if PLUGIN_CHECK
	.global plugin_pad
	.equ plugin_pad, 0x5C		@the length of the file, modulo 32KB

	.pushsection .late,"ax",%progbits
	.align 2
plugin_check:	@late_entry, then main (r0, r1: main's)
	ldr r12,=main
	ldr r2,=0x0203FBFC		@the game's address, from the menu (main.c pogoshell)
	ldr r2,[r2]
	and r3,r2,#0xFE000000
	cmp r3,#0x08000000
	bxne r12
	stmfd sp!,{r0,r1,r4-r6,lr}
	add r4,r2,#0x7F00
	add r4,r4,#0xFF
	mov r4,r4,lsr#15
	mov r4,r4,lsl#15		@where the arguments are if they are too low
	ldmia r4,{r0,r1}
	ldr r2,=0xFAB0BABE
	ldr r3,=0x80000050
	cmp r0,r2
	cmpeq r1,r3
	bne 9f
	ldmdb r4,{r0,r1}		@the 8 bytes before them: all 00 or all FF?
	cmp r0,r1
	cmpeq r0,r0,asr#31
	bne 1f
	ldr r2,[r4,#88]			@and the 3 behind (the 4th is the bank's last byte: some games have its number there)
	eor r2,r2,r0
	movs r2,r2,lsl#8
	beq 9f
1:	mov r4,#0x04000000		@nothing on the screen but the text, whatever the menu has left there
	mov r0,#0x80
	strh r0,[r4]
	mov r1,#0
	strh r1,[r4,#0x50]		@BLDCNT
	mov r2,#0x05000000
	strh r1,[r2]			@black
	ldr r2,=main_ui_selection		@no menu yet, as main says it: spaces are spaces (pocketnes_text.c drawtextl)
	mvn r3,#0
	str r3,[r2]
	ldr r3,=get_ready_to_display_text
	mov lr,pc
	bx r3
	mov r0,#3
	ldr r3,=cls
	mov lr,pc
	bx r3
	adr r5,plugin_text
2:	ldrb r0,[r5],#1			@the line on the screen
	mov r1,r5
	mov r2,#0
	ldr r3,=drawtext
	mov lr,pc
	bx r3
3:	ldrb r0,[r5],#1
	cmp r0,#0
	bne 3b
	ldrb r0,[r5]
	cmp r0,#0
	bne 2b
	mov r5,#1			@wait until A is up, then until it is down. Once a frame, by the line: there are no interrupts yet
4:	ldrh r0,[r4,#6]
	cmp r0,#160
	bhs 4b
5:	ldrh r0,[r4,#6]
	cmp r0,#160
	blo 5b
	ldr r0,[r4,#0x130]
	and r0,r0,#1
	cmp r0,r5
	bne 4b
	subs r5,r5,#1
	beq 4b
	mov r0,#3
	ldr r3,=cls
	mov lr,pc
	bx r3
	mov r0,#0x80
	strh r0,[r4]			@screen off, as the GBA starts
9:	ldmfd sp!,{r0,r1,r4-r6,lr}
	ldr r12,=main
	bx r12
	.ltorg
plugin_text:
	.byte 5
	.asciz "This game was damaged by the"
	.byte 6
	.asciz "menu of your flash cart when"
	.byte 7
	.asciz "it loaded the game."
	.byte 9
	.asciz "Make a .gba file of it with"
	.byte 10
	.asciz "the Satoru-Multi-Patcher and"
	.byte 11
	.asciz "start that one instead."
	.byte 13
	.asciz "A: start the game anyway"
	.byte 19
	.ascii "Satoru "
	.asciz VERSION
	.byte 0
	.align 2
	.popsection
#endif
