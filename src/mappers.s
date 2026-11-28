 .section .iwram.2, "ax", %progbits

@	#include "equates.h"
@	#include "memory.h"
@	#include "lcd.h"
@	#include "cart.h"
@	#include "io.h"

 .if RUMBLE
	@IMPORT DoRumble
 .endif
	global_func mbc0init
	global_func mbc1init
	global_func mbc2init
	global_func mbc3init
	global_func mbc4init
	global_func mbc5init
	global_func mbc6init
	global_func mbc7init
	global_func mmm01init
	global_func huc1init
	global_func huc3init
	global_func RamSelect
	.pushsection .text	@cart RAM enable is rare: kept out of IWRAM, which is full
 .if RUMBLE && RUMBLE_GPIO_BUILD
@----------------------------------------------------------------------------
RumbleGpio:	@r0=MBC5 rumble bit: rumble carts drive GPIO pin 3 with it, as GBA rumble carts do
@----------------------------------------------------------------------------
	ldrb_ r1,cartflags
	tst r1,#MBC_RUM
	beq RamSelect
	ldr r1,=0x080000c4
	mov r2,#8
	strh r2,[r1,#2]			@pin 3 output first, as reading the clock changes the directions
	strh r0,[r1]			@pin 3 = motor, the clock's pins low (idle)
	b RamSelect
 .endif
@----------------------------------------------------------------------------
RamSelect:
@----------------------------------------------------------------------------
	ldrb_ r0,mapperdata+2	@ram enable
@----------------------------------------------------------------------------
RamEnable:
@----------------------------------------------------------------------------
	strb_ r0,mapperdata+2
	and r0,r0,#0x0F
	cmp r0,#0x0A
	beq 1f
	@Auto save: RAM disabled after a 32KB game wrote to its cart RAM while it is not
	@written through to GBA SRAM (sram_W4 sets sram_dirty_flag): pack it into the save
	@once it stays disabled for 30 frames (frame_work in timeout.s)
	ldr r1,=sram_dirty_flag
	ldrb r1,[r1]
	movs r1,r1
	movne r1,#30
	strneb_ r1,autosave_wait
1:	cmp r0,#0x0A
	ldrne r1,=empty_W
	ldreq_ r1,sramwptr
	str_ r1,writemem_tbl+40
	str_ r1,writemem_tbl+44
	ldrne r1,=empty_R
	ldreq r1,=mem_RA0
	str_ r1,readmem_tbl_-40
	str_ r1,readmem_tbl_-44
	ldrb_ r0,mapperdata+4		@rambank
	b_long mapAB_
	.popsection

	.pushsection .text
@----------------------------------------------------------------------------
mbc0init:
@----------------------------------------------------------------------------
	.word void,void,void,void
	mov pc,lr

@mapperdata for mbc1:
@0	low 5 bits of rom bank number (00-1F), 00 becomes 01.
@1	high 2 bits of rom bank number
@2	sram enabled (0A if enabled)
@3	rom/ram bankswitch mode (0 for rom, 1 for ram)
@4	sram bank
@5	2 bits for either rom bank or sram bank
@6	1 on MBC1M multicarts: BANK2 is wired to bank bits 4-5 and BANK1 uses only 4 bits

@----------------------------------------------------------------------------
mbc1init:
@----------------------------------------------------------------------------
	.word RamEnable,MBC1map0,MBC1map1,MBC1mode

	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44

	@MBC1M multicart: an 8Mbit ROM whose bank $10 starts with the Nintendo logo again.
	@Its handlers live here in ROM rather than IWRAM, which has no room to spare.
	ldr r1,=INSTANT_PAGES
	ldr r0,[r1]			@bank 0
	ldrb r2,[r0,#0x148]
	cmp r2,#5
	bne 0f
	ldr r1,[r1,#0x10*4]		@bank $10
	ldr r2,[r0,#0x104]
	ldr r3,[r1,#0x104]
	cmp r2,r3
	ldreq r2,[r0,#0x110]
	ldreq r3,[r1,#0x110]
	cmpeq r2,r3
	ldreq r2,[r0,#0x120]
	ldreq r3,[r1,#0x120]
	cmpeq r2,r3
	bne 0f
	mov r2,#1
	strb_ r2,mapperdata+6
	ldr r0,=MBC1Mmap0
	str_ r0,writemem_tbl+8		@$2000-$3FFF
	str_ r0,writemem_tbl+12
0:
	mov pc,lr
@----------------------------------------------------------------------------
MBC1Mmap0:	@MBC1M BANK1 write
@----------------------------------------------------------------------------
	ands r0,r0,#0x1f
	moveq r0,#1
	strb_ r0,mapperdata
@----------------------------------------------------------------------------
MBC1Mmap4567:	@MBC1M $4000-$7FFF bank: BANK1 bits 0-3, BANK2 as bits 4-5
@----------------------------------------------------------------------------
	ldrb_ r0,mapperdata
	cmp r0,#0
	moveq r0,#1			@BANK1 not written yet
	and r0,r0,#0x0F
	ldrb_ r1,mapperdata+1
	orr r0,r0,r1,lsl#4
	b_long map4567_
	
	.popsection
@----------------------------------------------------------------------------
MBC1map0:
@----------------------------------------------------------------------------
	ands r0,r0,#0x1f
    moveq r0,#1
	strb_ r0,mapperdata
	ldrb_ r1,mapperdata+1
	orr r0,r0,r1,lsl#5
    tst r0,#0x1f  @ r0 = rom bank.  If lower 5 bits = 0s
    addeq r0,r0,#1  @ Add 1
	b map4567_
	
	.pushsection .text
@----------------------------------------------------------------------------
MBC1map1:
@----------------------------------------------------------------------------
	and r0,r0,#0x03
	strb_ r0,mapperdata+5		@Ram/Rom bank select.
	ldrb_ r0,mapperdata+3
@----------------------------------------------------------------------------
MBC1mode:
@----------------------------------------------------------------------------
	strb_ r0,mapperdata+3
	ldrb_ r1,mapperdata+5
	strb_ r1,mapperdata+1		@BANK2 is bits 5-6 of the $4000-$7FFF bank in both modes
	tst r0,#1
	moveq r1,#0
	strb_ r1,mapperdata+4		@mode 1: BANK2 also selects the RAM bank...
	str lr,[sp,#-4]!
	ldrb_ r2,mapperdata+6
	cmp r2,#0
	moveq r0,r1,lsl#5
	movne r0,r1,lsl#4		@MBC1M
	bl map0123_			@...and the $0000-$3FFF bank (masked to 0 on carts up to 512kB)

	ldrb_ r2,mapperdata+6
	cmp r2,#0
	beq 1f
	bl MBC1Mmap4567			@(clobbers flags)
	ldr lr,[sp],#4
	b RamSelect
1:
	ldrb_ r0,mapperdata
	ldrb_ r1,mapperdata+1
	orr r0,r0,r1,lsl#5
    tst r0,#0x1f  @ r0 = rom bank.  If lower 5 bits = 0s (BANK1 not written yet)
    addeq r0,r0,#1  @ Add 1
	bl map4567_
	ldr lr,[sp],#4
	b RamSelect

@----------------------------------------------------------------------------
mbc2init:
@----------------------------------------------------------------------------
	.word MBC2map,MBC2map,void,void

	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44

	mov pc,lr
	.popsection
@----------------------------------------------------------------------------
MBC2map:	@$0000-$3FFF: address bit 8 clear = RAM enable, set = ROM bank
@----------------------------------------------------------------------------
	tst addy,#0x0100
	beq_long MBC2RamEnable
	ands r0,r0,#0xf
	moveq r0,#1
	b map4567_
	.pushsection .text
@----------------------------------------------------------------------------
MBC2RamEnable:	@like RamEnable, but with MBC2's 512 x 4-bit RAM handlers
@----------------------------------------------------------------------------
	strb_ r0,mapperdata+2
	and r0,r0,#0x0F
	cmp r0,#0x0A
	ldrne r1,=empty_W
	ldreq r1,=MBC2_RAM_W
	str_ r1,writemem_tbl+40
	str_ r1,writemem_tbl+44
	ldrne r1,=empty_R
	ldreq r1,=MBC2_RAM_R
	str_ r1,readmem_tbl_-40
	str_ r1,readmem_tbl_-44
	mov pc,lr
@----------------------------------------------------------------------------
MBC2_RAM_R:	@512 cells repeat across $A000-$BFFF; the upper nibble reads as 1s
@----------------------------------------------------------------------------
	ldr_ r1,memmap_tbl+40
	bic r2,addy,#0x1E00
	ldrb r0,[r1,r2]
	orr r0,r0,#0xF0
	mov pc,lr
@----------------------------------------------------------------------------
MBC2_RAM_W:	@fold the address into the 512 cells, then the normal SRAM write
@----------------------------------------------------------------------------
	bic addy,addy,#0x1E00
	ldr_ pc,sramwptr

@----------------------------------------------------------------------------
mbc3init:
@----------------------------------------------------------------------------
	.word mbc3ramenable,map4567_,mbc3bank,mbc3latchtime

	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44

	stmfd sp!,{r3,r12,lr}		@the clock (rtc.c), from the GBA cart's clock if it has one
	ldr r0,=rtc_present
	mov lr,pc
	bx r0
	movs r0,r0
	beq 0f
	bl_long gettime			@-> mapperdata+24: date, time (BCD)
	ldr r1,=mapperdata+24
	add r0,globalptr,r1
0:	ldr_ r1,frame
	ldr r2,=rtc_init
	mov lr,pc
	bx r2
	ldrb_ r0,cartflags		@MBC30 (64KB cart RAM) on its own: its cart RAM is GBA SRAM
	ldr r1,=mbc30_raw_select	@(sram.c)
	mov lr,pc
	bx r1
	cmp r0,#0
	ldrne r0,=sram_W		@write the mapped byte only (sram_W2 would copy it into GBA SRAM)
	strne_ r0,sramwptr
	ldmfd sp!,{r3,r12,lr}
	mov pc,lr
@----------------------------------------------------------------------------
mbc30_map:	@MBC30 on its own (sram.c mbc30_raw): cart RAM bank 0-7 is GBA SRAM $0000 + bank * 8KB
@----------------------------------------------------------------------------
	ldr r0,=mbc30_raw
	ldrb r0,[r0]
	cmp r0,#0
	moveq pc,lr
	ldrb_ r0,mapperdata+4
	and r0,r0,#7
	mov r1,#0x0E000000
	sub r1,r1,#0xA000
	add r1,r1,r0,lsl#13
	str_ r1,memmap_tbl+40
	str_ r1,memmap_tbl+44
	ldr pc,=flush
@----------------------------------------------------------------------------
mbc3ramenable:	@$0000-$1FFF: cart RAM and clock on/off
@----------------------------------------------------------------------------
	stmfd sp!,{lr}
	bl RamEnable
	ldmfd sp!,{lr}
	ldrb_ r0,mapperdata+4
	tst r0,#8
	bne mbc3rtcsel			@a clock register is selected: it, not cart RAM
	b mbc30_map
@----------------------------------------------------------------------------
mbc3latchtime:	@$6000-$7FFF: 0 then 1 latches the clock
@----------------------------------------------------------------------------
	ldrb_ r1,mapperdata+3
	strb_ r0,mapperdata+3
	eor r1,r1,r0
	and r1,r1,r0
	cmp r1,#1
	movne pc,lr
	mvn r0,#0			@latch
	b mbc3rtc_call
@----------------------------------------------------------------------------
mbc3bank:	@$4000-$5FFF: cart RAM bank 0-3, or clock register 8-C
@----------------------------------------------------------------------------
	strb_ r0,mapperdata+4
	tst r0,#8
	bne mbc3rtcsel
	stmfd sp!,{lr}
	bl RamSelect
	ldmfd sp!,{lr}
	b mbc30_map
mbc3rtcsel:	@r0 = 8-$F: the clock register, if cart RAM (and clock) is enabled
	ldrb_ r1,mapperdata+2
	and r1,r1,#0x0F
	cmp r1,#0x0A
	bne 1f
	cmp r0,#0x0C
	bhi 1f
	ldr r1,=mbc3rtc_W
	str_ r1,writemem_tbl+40
	str_ r1,writemem_tbl+44
	ldr r1,=mbc3rtc_R
	b 2f
1:	ldr r1,=empty_W
	str_ r1,writemem_tbl+40
	str_ r1,writemem_tbl+44
	ldr r1,=empty_R
2:	str_ r1,readmem_tbl_-40
	str_ r1,readmem_tbl_-44
	mov pc,lr
@----------------------------------------------------------------------------
mbc3rtc_R:	@$A000-$BFFF read, clock register selected: its latched value
@----------------------------------------------------------------------------
	ldrb_ r0,mapperdata+4
	sub r0,r0,#8
	ldr r1,=rtc_latched
	ldrb r0,[r1,r0]
	mov pc,lr
@----------------------------------------------------------------------------
mbc3rtc_W:	@$A000-$BFFF write, clock register selected: r0 = value
@----------------------------------------------------------------------------
	and r0,r0,#0xFF
	ldrb_ r1,mapperdata+4
	orr r0,r0,r1,lsl#8
	stmfd sp!,{lr}
	bl mbc3rtc_call
	ldmfd sp!,{lr}
	stmfd sp!,{r0-r3,r12,lr}	@keep the setting in the save: rtc_persist(the GBA cart clock now, or 0)
	ldr r0,=rtc_present
	mov lr,pc
	bx r0
	movs r0,r0
	beq 0f
	bl_long gettime
	ldr r1,=mapperdata+24
	add r0,globalptr,r1
0:	ldr r12,=rtc_persist		@rtc.c
	mov lr,pc
	bx r12
	ldmfd sp!,{r0-r3,r12,lr}
	mov pc,lr
mbc3rtc_call:	@rtc_access(frame, scanline | cycles a line << 8, cycles, r0: -1 latch / reg << 8 | value)
	stmfd sp!,{r0-r3,r12,lr}
	mov r3,r0
	ldr_ r0,frame
	ldr_ r1,cyclesperscanline
	mov r1,r1,lsr#4			@456, or 912 in double speed
	ldrb_ r2,scanline
	orr r1,r2,r1,lsl#8
	mov r2,cycles
	ldr r12,=rtc_access		@rtc.c
	mov lr,pc
	bx r12
	ldmfd sp!,{r0-r3,r12,lr}
	mov pc,lr
	.ltorg
	

@----------------------------------------------------------------------------
mbc5init:
@----------------------------------------------------------------------------
	.word RamEnable,MBC5map0,MBC5RAMB,void

	mov r0,#1			@ROM bank 1 at power on: a write to $3000 alone (bit 8) keeps it
	strb_ r0,mapperdata		@(Fort Boyard writes $3000 first: bank 0 there crashed it)
	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44

	mov pc,lr
	.popsection
@----------------------------------------------------------------------------
MBC5map0:
@----------------------------------------------------------------------------
	tst addy,#0x1000
	andne r0,r0,#0x01
	strneb_ r0,mapperdata+1
	streqb_ r0,mapperdata
	ldr_ r0,mapperdata
	b map4567_
@----------------------------------------------------------------------------
MBC5RAMB:
@----------------------------------------------------------------------------
	strb_ r0,mapperdata+4
@	tst r0,#0x08		;rumble motor.
	and r0,r0,#0x8
 .if RUMBLE
	ldr r1,=DoRumble
	str r0,[r1]
 .if EZFLASH_DE_BUILD
    cmp r0,#0x8
	bne no_Rumble
	STMFD   SP!, {R1-R3}
	ldr 	r1,=0xD200
	ldr 	r2,=0x1500
	ldr 	r3,=0x9fe0000
	strh 	r1,[r3]
	ldr 	r3,=0x8000000
	strh  r2,[r3]
	ldr 	r3,=0x8020000
	strh 	r1,[r3]
	ldr 	r3,=0x8040000
	strh  r2,[r3]
	ldr 	r3,=0x9E20000
	mov 	r1,#0xF1
	strh  r1,[r3]
	ldr 	r3,=0x9FC0000
	strh  r2,[r3]
	
	mov		R2, #0x8000000
	add r2,#0x1000
	
	mov		r3,#2
	strh  r3,[r2]
	
set_off:
	mov		r3,#0
	strh  r3,[r2]
	LDMFD   SP!, {R1-R3}
no_Rumble:
	@--
 .endif
 .endif
 .if RUMBLE && RUMBLE_GPIO_BUILD
	b_long RumbleGpio
 .else
	b_long RamSelect
 .endif

	.pushsection .text
@----------------------------------------------------------------------------
mbc7init:	@MBC7 (Kirby Tilt 'n' Tumble, Command Master): MBC5-like ROM banking, a 2-axis
@----------------------------------------------------------------------------
	@accelerometer and a 93LC56/66 serial EEPROM at $A000-$AFFF (mbc7.c). The EEPROM is the
	@cart's battery save: it lives in XGB_SRAM (512 bytes, sramsize 5 as for MBC2) and is
	@written through sramwptr like cart RAM. mapperdata: see mbc7.c
	.word MBC7ramen,MBC7map,MBC7ramb,void

	ldr r0,=empty_W			@registers off until $0A to $0000 and $40 to $4000
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44
	ldrb_ r0,cartflags
	orr r0,r0,#MBC_TIL		@refreshNESjoypads: the D-pad also tilts (mbc7_joypad)
	strb_ r0,cartflags
	stmfd sp!,{r3,r12,lr}
	ldr r0,=INSTANT_PAGES
	ldr r0,[r0]			@bank 0: the header
	blx_long mbc7_reset
	ldmfd sp!,{r3,r12,lr}
	mov pc,lr
	.popsection
@----------------------------------------------------------------------------
MBC7map:
@----------------------------------------------------------------------------
	ands r0,r0,#0x7f
	moveq r0,#1
	strb_ r0,mapperdata
	b map4567_
	.pushsection .text
@----------------------------------------------------------------------------
MBC7ramen:	@$0000-$1FFF: $0A is half of the register enable, anything else clears both
@----------------------------------------------------------------------------
	ldrb_ r1,mapperdata+1
	cmp r0,#0x0A
	orreq r1,r1,#1
	movne r1,#0
	b MBC7select
@----------------------------------------------------------------------------
MBC7ramb:	@$4000-$5FFF: $40 is the other half
@----------------------------------------------------------------------------
	ldrb_ r1,mapperdata+1
	cmp r0,#0x40
	orreq r1,r1,#2
	bicne r1,r1,#2
MBC7select:
	strb_ r1,mapperdata+1
	cmp r1,#3
	ldreq r1,=MBC7_W
	ldrne r1,=empty_W
	str_ r1,writemem_tbl+40
	str_ r1,writemem_tbl+44
	ldreq r1,=MBC7_R
	ldrne r1,=empty_R
	str_ r1,readmem_tbl_-40
	str_ r1,readmem_tbl_-44
	mov pc,lr
@----------------------------------------------------------------------------
MBC7restore:	@after a state is loaded (AfterLoadState)
@----------------------------------------------------------------------------
	ldrb_ r1,mapperdata+1
	b MBC7select
@----------------------------------------------------------------------------
MBC7_R:	@$A000-$BFFF read, registers enabled: address bits 4-7 select the register
@----------------------------------------------------------------------------
	tst addy,#0x1000
	and r1,addy,#0xF0
	movne r1,#0xF0			@$B000-$BFFF: $FF
	subs r1,r1,#0x20
	bcc 1f				@$Ax0x, $Ax1x: $FF
	cmp r1,#0x30
	bls 2f				@$Ax2x-$Ax5x: the latched X lo, X hi, Y lo, Y hi
	cmp r1,#0x40
	moveq r0,#0			@$Ax6x
	moveq pc,lr
	cmp r1,#0x60
	ldreqb_ r0,mapperdata+2		@$Ax8x: EEPROM pins (DO in bit 0)
	moveq pc,lr
1:	mov r0,#0xFF
	mov pc,lr
2:	ldr r2,=mapperdata+20
	add r2,r2,r1,lsr#4
	ldrb r0,[globalptr,r2]
	mov pc,lr
@----------------------------------------------------------------------------
MBC7_W:	@$A000-$BFFF write, registers enabled: r0 = value
@----------------------------------------------------------------------------
	tst addy,#0x1000
	movne pc,lr
	and r1,addy,#0xF0
	cmp r1,#0x80
	cmpne r1,#0x10
	cmpne r1,#0x00
	movne pc,lr
	stmfd sp!,{r3-r5,addy,lr}
	and r0,r0,#0xFF
	ldr_ r2,XGBjoypad
	ldr_ r3,frame
	ldr_ r4,memmap_tbl+40
	add r4,r4,#0xA000		@the EEPROM: XGB_SRAM
	stmfd sp!,{r4}			@(fifth argument)
	blx_long mbc7_write		@(r0 value, r1 register, r2 GBA keys, r3 frame, eeprom)
	add sp,sp,#4
	movs r5,r0			@-1, or bytes changed << 16 | first byte
	bmi 9f
	mov r4,r5,lsl#16
	mov r4,r4,lsr#16		@first byte
	add r5,r4,r5,lsr#16		@end
3:	ldr_ r1,memmap_tbl+40
	add addy,r4,#0xA000
	ldrb r0,[r1,addy]
	mov lr,pc
	ldr_ pc,sramwptr		@XGB_SRAM and its live copy in GBA SRAM, as for cart RAM
	add r4,r4,#1
	cmp r4,r5
	bcc 3b
9:	ldmfd sp!,{r3-r5,addy,lr}
	mov pc,lr
@----------------------------------------------------------------------------
mbc7_joypad:	@from refreshNESjoypads with MBC_TIL: r0 = GB joypad state
@----------------------------------------------------------------------------
	@The D-pad tilts the cart (mbc7.c) and is hidden from the game, except while R is held
	@(L+Left is the screen mode); in Command Master (mapperdata+10 bit 0) the other way round
	ldr_ r1,XGBjoypad
	ands r1,r1,#0x100
	movne r1,#1
	ldrb_ r2,mapperdata+10
	and r2,r2,#1
	cmp r1,r2
	biceq r0,r0,#0xF0
	str_ r0,joy0state
	bx lr
	.ltorg
	.popsection

	.pushsection .text
@----------------------------------------------------------------------------
huc1init:
@----------------------------------------------------------------------------
	.word HUC1ramenable,HUC1map0,HUC1ramb,void

	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44

	mov pc,lr
@----------------------------------------------------------------------------
HUC1ramenable:	@$0000-$1FFF: $0E selects the infrared port, anything else cart RAM
@----------------------------------------------------------------------------
	cmp r0,#0x0E
	movne r0,#0x0A
	b RamEnable
@----------------------------------------------------------------------------
HUC1ramb:	@$4000-$5FFF: cart RAM bank only (not MBC1's upper ROM bank bits)
@----------------------------------------------------------------------------
	strb_ r0,mapperdata+4
	b RamSelect
	.popsection
@----------------------------------------------------------------------------
HUC1map0:
@----------------------------------------------------------------------------
	ands r0,r0,#0x3f
	moveq r0,#1
	strb_ r0,mapperdata
@	ldrb r1,mapperdata+1
@	orr r0,r0,r1,lsl#5
	b map4567_

	.pushsection .text
@----------------------------------------------------------------------------
huc3init:
@----------------------------------------------------------------------------
	.word huc3mode,map4567_,MBC5RAMB,void

	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44
	mov r0,#0
	strb_ r0,mapperdata+5			@HuC-3 mode
	stmfd sp!,{r3,lr}
	blx_long huc3_reset
	ldmfd sp!,{r3,lr}
	mov pc,lr

huc3mode:	@$0000-$1FFF: $0A cart RAM, $00 cart RAM read-only, $0B-$0D the clock port (huc3.c)
	strb_ r0,mapperdata+5
	cmp r0,#0x0A
	beq RamEnable
	ldr r1,=empty_W
	ldr r2,=empty_R
	cmp r0,#0x00
	ldreq r2,=mem_RA0
	sub r0,r0,#0x0B
	cmp r0,#2
	ldrls r1,=huc3_W
	ldrls r2,=huc3_R
	str_ r1,writemem_tbl+40
	str_ r1,writemem_tbl+44
	str_ r2,readmem_tbl_-40
	str_ r2,readmem_tbl_-44
	mov pc,lr

huc3_W:	@$A000-$BFFF write in modes $0B-$0D
	stmfd sp!,{r3,addy,lr}
	ldrb_ r1,mapperdata+5
	blx_long huc3_write
	ldmfd sp!,{r3,addy,lr}
	mov pc,lr

huc3_R:	@$A000-$BFFF read in modes $0B-$0D
	stmfd sp!,{r3,addy,lr}
	ldrb_ r0,mapperdata+5
	blx_long huc3_read
	ldmfd sp!,{r3,addy,lr}
	mov pc,lr

@----------------------------------------------------------------------------
mmm01init:
mbc4init:
mbc6init:
@----------------------------------------------------------------------------
	.word RamEnable,map4567_,void,void

	ldr r0,=empty_W					@ Disable RAM = $00
	str_ r0,writemem_tbl+40
	str_ r0,writemem_tbl+44
	ldr r0,=empty_R					@ disabled RAM reads as $FF
	str_ r0,readmem_tbl_-40
	str_ r0,readmem_tbl_-44

	mov pc,lr
	.popsection

@----------------------------------------------------------------------------
@----------------------------------------------------------------------------
	@.end
