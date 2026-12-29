@Direct-Save of SuperFW (SuperChis and SuperCard, make VARIANT=superchis only). SuperFW writes a game's save to the SD card
@by itself if it knows its flash functions: it looks for the name of Nintendo's library (at a word address), for the table of
@that library with where they are, and for the first instructions of the one that reads. When it starts the game it puts its
@own functions in their place, for a save of 128 KB: a sector (4 KB) is read from the SD card or written to it. So these are
@only the places for them: directsave.c calls two of them, and only if they are SuperFW's.
	.global ds_sum
	.type ds_sum, %function
ds_sum:	@u32 ds_sum(const u8 *p, u32 size) (C; size: 32 bytes at a time). In 4 KB autosave_sum (timeout.s) can miss two changes 1 KB
	stmfd sp!,{r4-r11,lr}	@apart: what they add is turned as far for both, and was gone at bit 31 ($01 -> $02 in both)
	sub sp,sp,#80		@The loop runs on the stack: from the cart it took twice as long
	mov lr,sp
	adr r12,1f
	ldmia r12!,{r2-r11}
	stmia lr!,{r2-r11}
	ldmia r12,{r2-r11}
	stmia lr,{r2-r11}
	ldr r2,=0x9E3779B1
	ldr r3,=0x85EBCA77
	mov lr,pc
	bx sp
	mov r0,r2
	add sp,sp,#80
	ldmfd sp!,{r4-r11,lr}
	bx lr
1:	ldmia r0!,{r4-r11}	@20 instructions
	eor r2,r4,r2,ror#15
	mul r12,r2,r3
	eor r12,r5,r12,ror#15
	mul r2,r12,r3
	eor r2,r6,r2,ror#15
	mul r12,r2,r3
	eor r12,r7,r12,ror#15
	mul r2,r12,r3
	eor r2,r8,r2,ror#15
	mul r12,r2,r3
	eor r12,r9,r12,ror#15
	mul r2,r12,r3
	eor r2,r10,r2,ror#15
	mul r12,r2,r3
	eor r12,r11,r12,ror#15
	mul r2,r12,r3
	subs r1,r1,#32
	bgt 1b
	bx lr
	.global ds_fields
	.type ds_fields, %function
ds_fields:	@u32 ds_fields(const u8 *p, u16 *seen, u32 *sum) (C): 4 KB (p: a multiple of 4 KB) in fields of 128 bytes. Which of them (bits) are
	stmfd sp!,{r2,r4-r9,r11,lr}	@not as in seen, which has them then, and the sum of all. Only the inner loop runs on the stack
	sub sp,sp,#48
	mov lr,sp
	adr r12,2f
	ldmia r12!,{r2-r7}
	stmia lr!,{r2-r7}
	ldmia r12,{r2-r7}
	stmia lr,{r2-r7}
	ldr r3,=0x85EBCA77
	ldr r11,=0x9E3779B1
	mov r9,r11
	mov r8,#0
1:	mov r2,r11
	mov lr,pc
	bx sp
	eor r12,r2,r9,ror#15
	mul r9,r12,r3
	ldrh r4,[r1]
	mov r2,r2,lsr#16
	strh r2,[r1],#2
	cmp r4,r2
	mov r8,r8,lsr#1
	orrne r8,r8,#0x80000000
	movs r12,r0,lsl#20
	bne 1b
	add sp,sp,#48
	ldmfd sp!,{r2,r4-r7}
	str r9,[r2]
	mov r0,r8
	ldmfd sp!,{r8,r9,r11,lr}
	bx lr
2:	ldmia r0!,{r4-r7}	@12 instructions
	eor r2,r4,r2,ror#15
	mul r12,r2,r3
	eor r12,r5,r12,ror#15
	mul r2,r12,r3
	eor r2,r6,r2,ror#15
	mul r12,r2,r3
	eor r12,r7,r12,ror#15
	mul r2,r12,r3
	tst r0,#0x70
	bne 2b
	bx lr
	#if DS_MEND
	.global ds_write
	.type ds_write, %function
ds_write:	@void ds_write(u32 *at, u32 *ram) (C): 04000204 to there in the game, the cart's SDRAM. What does it runs from ram
	stmfd sp!,{r4-r7,lr}
	adr r2,8f
	mov r3,#9f-8f
0:	subs r3,r3,#4
	ldr r12,[r2,r3]
	str r12,[r1,r3]
	bne 0b
	mov r4,#REG_BASE
	ldr r5,[r4,#REG_IME]
	str r4,[r4,#REG_IME]		@(=0)
	mov lr,pc
	bx r1
	str r5,[r4,#REG_IME]
	ldmfd sp!,{r4-r7,lr}
	bx lr
8:	add r3,r4,#0x200		@(not as a word: SuperFW looks for that one here, too)
	ldrh r12,[r3,#4]		@WAITCNT
	strh r4,[r3,#4]			@0: the slowest
	mov r6,#0x0A000000		@The mode register is the last halfword of the ROM: twice the magic number, twice the mode, as SuperFW does it
	mov r2,#0xA500			@when it writes its patches: 5, SDRAM that can be written, SD card off. Then 1: read only, as it starts the game
	orr r2,r2,#0x5A
	mov r7,#5
	strh r2,[r6,#-2]
	strh r2,[r6,#-2]
	strh r7,[r6,#-2]
	strh r7,[r6,#-2]
	mov r7,#0x200
	orr r7,r7,#4
	strh r7,[r0]
	mov r7,#0x400
	strh r7,[r0,#2]
	mov r7,#1
	strh r2,[r6,#-2]
	strh r2,[r6,#-2]
	strh r7,[r6,#-2]
	strh r7,[r6,#-2]
	strh r12,[r3,#4]
	bx lr
9:
	#endif
	#if DS_BACKGROUND
@The thread (directsave.c): ds_context is its registers r0-r14, pc, cpsr, then the game's sp, and what its function has returned
 T_PC = 60
 T_CPSR = 64
 T_GAME = 68
 T_RESULT = 72
	.global ds_go
	.type ds_go, %function
ds_go:	@int ds_go(ds_context *t, u32 ticks) (C, system mode): the thread goes on, for so many ticks of 64 cycles, 0: to its end. 1: it is through
	stmfd sp!,{r4-r11,lr}
	mov r4,sp
	mov r5,r1
	str r4,[r0,#T_GAME]
	ldr r2,=ds_running
	str r0,[r2]
	mov r3,#REG_BASE
	str r3,[r3,#REG_IME]		@(=0)
	ldr r2,=ds_timer		@(each time: a layout can have written over it, layout.c)
	ldr r12,=timerfptr
	str r2,[r12]
	add r12,r3,#REG_IE
	ldrh r2,[r12]
	orr r2,r2,#0x20			@timer 2: nobody else has it
	strh r2,[r12]
	mov r2,#0x20
	strh r2,[r12,#2]		@(IF)
	cmp r1,#0
	rsbne r1,r1,#0x10000
	orrne r1,r1,#0x00C10000		@on, with its interrupt, a tick is 64 cycles
	str r1,[r3,#REG_TM0D+8]
	msr cpsr_c,#0x92		@interrupt mode, and none can come before the thread runs
	cmp r5,#0
	movne sp,r4			@Timer 2's interrupt can come in those that come in one another, and they have 112 bytes, 32 each. The
	mov lr,r0			@game's stack has much more, and nobody needs it now
	ldr r0,[lr,#T_CPSR]
	msr spsr_cxsf,r0
	mov r0,#1
	str r0,[r3,#REG_IME]
	ldmia lr,{r0-r14}^		@the registers of system mode
	mov r0,r0
	ldr lr,[lr,#T_PC]
	movs pc,lr

ds_timer:	@lcd.s irqhandler, for whatever is not the display's (r0): timer 2, the thread's time is over. System mode, interrupts
	tst r0,#0x20			@are on, and lr is on the stack of what was interrupted
	ldreq pc,=pcm_irq
	tst r0,#0x10			@(timer 1's as well)
	beq 0f
	stmfd sp!,{r0,lr}
	ldr r1,=pcm_irq
	mov lr,pc
	bx r1
	ldmfd sp!,{r0,lr}
0:
	mov r3,#REG_BASE
	mov r1,#0
	str r1,[r3,#REG_TM0D+8]
	ldr r2,=ds_running
	ldr r2,[r2]
	ldr r1,[r2,#T_GAME]
	msr cpsr_c,#0x92
	sub r12,r1,#32			@(the BIOS has 24 bytes there, and irqhandler 8)
	cmp sp,r12
	bne 1f
	mov lr,r2
	stmia lr,{r0-r14}^		@r4-r11 are the thread's
	mov r0,r0
	ldr r0,[sp],#8			@spsr, irqhandler's lr
	str r0,[lr,#T_CPSR]
	ldmfd sp!,{r0-r3}
	stmia lr,{r0-r3}
	ldmfd sp!,{r0,r1}
	str r0,[lr,#12*4]
	sub r1,r1,#4
	str r1,[lr,#T_PC]
	ldr r1,[lr,#13*4]
	ldr r0,[r1],#4
	str r1,[lr,#13*4]
	str r0,[lr,#14*4]
	mov r0,#0
	b ds_game
1:	msr cpsr_c,#0x1F		@It has come in another interrupt: that has to end first. Again in 2000 cycles
	ldr r1,=0x00C1FFE0
	str r1,[r3,#REG_TM0D+8]
	bx lr

	.global ds_over
	.type ds_over, %function
ds_over:	@the thread's function comes back here
	mov r3,#REG_BASE
	str r3,[r3,#REG_IME]		@(=0)
	mov r1,#0
	str r1,[r3,#REG_TM0D+8]
	add r12,r3,#REG_IE
	mov r1,#0x20			@(it may have come just now)
	strh r1,[r12,#2]
	ldr r2,=ds_running
	ldr r2,[r2]
	str r0,[r2,#T_RESULT]
	mov r0,#1
	msr cpsr_c,#0x92
	str r0,[r3,#REG_IME]
ds_game:	@interrupt mode, none can come. r0: ds_go returns it
	ldr r1,=ds_running
	ldr r1,[r1]
	ldr r1,[r1,#T_GAME]
	ldr sp,=__sp_irq
	msr cpsr_c,#0x9F
	mov sp,r1
	msr cpsr_c,#0x1F
	ldmfd sp!,{r4-r11,lr}
	bx lr

	.global ds_vector
	.type ds_vector, %function
ds_vector:	@void ds_vector(void) (C): Satoru gets the GBA's interrupts itself, not from SuperFW
	mov r1,#REG_BASE		@(03FFFFFC is 03007FFC. That word would be another one: SuperFW's patches see to that)
	ldr r0,=irqhandler
	str r0,[r1,#-4]
	bx lr

	.global ds_writer
	.type ds_writer, %function
ds_writer:	@u32 ds_writer(u32 writer) (C): the routine that writes the game's cart RAM ($A000-$BFFF) from now on. Returns the one before
	ldr r12,=GLOBAL_PTR_BASE
	ldr r1,[r12,#sramwptr]
	str r0,[r12,#sramwptr]
	ldr r2,[r12,#writemem_tbl+40]
	cmp r2,r1			@(if it is switched on)
	streq r0,[r12,#writemem_tbl+40]
	ldr r2,[r12,#writemem_tbl+44]
	cmp r2,r1
	streq r0,[r12,#writemem_tbl+44]
	mov r0,r1
	bx lr
	.global ds_frozen_W
ds_frozen_W:	@sram write ($A000-$BFFF) while the thread has GBA SRAM: as sram_W
	ldr_ r1,memmap_tbl+40
	strb r0,[r1,addy]
	mov pc,lr

	.global ds_follow
	.type ds_follow, %function
ds_follow:	@void ds_follow(u8 *sram, const u8 *now, u32 size) (C, the thread): GBA SRAM gets what the game has written to EWRAM only. It may
	stmfd sp!,{r4,lr}		@go on at any time in between, and writes to both by now: so not between the load and the store
	mov lr,#REG_BASE
1:	ldrb r3,[r1],#1
	ldrb r4,[r0],#1
	cmp r3,r4
	beq 2f
	strb lr,[lr,#REG_IME]		@(=0)
	ldrb r3,[r1,#-1]
	strb r3,[r0,#-1]
	mov r3,#1
	strb r3,[lr,#REG_IME]
2:	subs r2,r2,#1
	bne 1b
	ldmfd sp!,{r4,lr}
	bx lr
	#endif
	.ltorg
	.align 2
	.ascii "FLASH1M_V103\0\0\0\0"
	.word 0				@(an address of the ROM here would make it another table)
	.word flash_write_sector	@the table: write a sector, erase all, erase a sector, wait, how long
	.word flash_erase_all
	.word flash_erase_sector
	.word flash_wait
	.word flash_wait
	.word 0x20000,0x1000		@bytes in all, in a sector
	.byte 12,0			@the sector's size as a shift
	.hword 32,0,0,0,0		@how many sectors, and four numbers for the chip
	.hword 0x09C2			@which chip: Macronix's, 128 KB
	.align 2

	.thumb
	.macro flash_place name
	.balign 4
	.global \name
	.type \name, %function
	.thumb_func
\name:
	.endm
	.macro flash_room name		@256 bytes for each, SuperFW's need up to 100
	.space 256-(.-\name)
	.endm

	flash_place flash_write_sector	@int flash_write_sector(u32 sector, const u8 *from): 0, or an error
	mov r0,#1			@(directsave.c: 0x2001 here says that it is still Satoru's)
	bx lr
	flash_room flash_write_sector
	flash_place flash_erase_all
	mov r0,#1
	bx lr
	flash_room flash_erase_all
	flash_place flash_erase_sector
	mov r0,#1
	bx lr
	flash_room flash_erase_sector
	flash_place flash_wait
	mov r0,#1
	bx lr
	.balign 4
	flash_place flash_read		@int flash_read(u32 sector, u32 offset, u8 *to, u32 size). Eight instructions that SuperFW
	push {r4,r7,lr}			@knows it by, and the way out again
	sub sp,#0xA4
	mov r7,sp
	str r1,[r7,#4]
	str r2,[r7,#8]
	str r3,[r7,#12]
	.hword 0x1C39			@add r1,r7,#0
	strh r0,[r1]
	add sp,#0xA4
	mov r0,#1
	pop {r4,r7}
	pop {r3}
	bx r3
	flash_room flash_read
	.balign 4
	.arm
