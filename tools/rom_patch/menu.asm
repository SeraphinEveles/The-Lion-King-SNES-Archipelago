; ============================================================ level select
; Runs on the title screen, in place of its main loop, until a level is chosen.

!Attr = $2C00+$0100-$20                  ; the white text of the title screen
!Dim  = $2000+$0100-$20

LevelSelect:
    rep #$30
    lda #$0000
    tcd
    sta.l !ToMenu
    sta.l !Leaving
    sta.l !EndFlag
    sta.l !FlipTimer
    sta.l !NoCount
    sta.l !DeathIn
    sta.l !MsgTimer
    sta.l !Refresh
    dec
    sta.l !Held                          ; buttons held since before do not count
    lda #$00FF
    sta.l !Current
    sep #$30
    lda #$00
    pha
    plb
    lda #$81
    sta.l $004200
    lda #$0F                             ; full brightness
    sta $0057
    lda #$01
    sta $0056
    lda #$5C                             ; the text layer
    sta.l $002109
    lda #$03
    sta.l $00210C
    lda #$15                             ; picture, text and sprites
    sta.l $00212C
    rep #$30
    jsr ClearText
    ldx.w #(2*32+3)*2
    ldy.w #TextTitle
    jsr Text
    ldx.w #(4*32+3)*2
    ldy.w #TextHelp
    jsr Text
    jsr FirstCursor

.loop
    jsr HideSprites
    lda.l !Refresh
    bne +
    jsr DrawMenu
    lda #$0008
+   dec
    sta.l !Refresh
    lda #$0001
    sta $0A8F                            ; send the text to the screen
    jsl $C098DD                          ; wait for the next frame
    rep #$30
    jsl $C0A06E                          ; read the controller
    rep #$30
    lda.l $004218                        ; only buttons that were just pressed
    pha
    eor.l !Held
    and $01,s
    sta.l !Tmp
    pla
    cmp.l !Held
    sta.l !Held
    bne .fresh
    and #$0C00                           ; or directions held for a while
    beq .fresh
    lda.l !Repeat
    dec
    sta.l !Repeat
    bne .input
    lda #$0006
    sta.l !Repeat
    lda.l !Held
    and #$0C00
    sta.l !Tmp
    bra .input
.fresh
    lda #$0014
    sta.l !Repeat
.input
    lda.l !Tmp
    bit #$0800
    bne .up
    bit #$2400
    bne .down
    bit #$D0C0
    bne .choose
    jmp .loop

.up
    jsr PreviousRow
    bra .moved
.down
    jsr NextRow
.moved
    lda #$0000
    sta.l !Refresh
    lda #$0005
    jsr Sound
    jmp .loop

.choose
    lda.l !Cursor
    jsr IsOpen
    bne +
    lda #$0012
    jsr Sound
    jmp .loop
+   lda #$0006
    jsr Sound

    lda.l !Lives
    cmp #$0003
    bcs +
    lda #$0003
    sta.l !Lives
+   lda.l !Continues
    bne +
    inc
    sta.l !Continues
+   jsl ApplyUpgrades
    lda #$0000
    sta.l $7FFFA2
    lda.l !Cursor
    sta.l !Level

    sep #$20
    lda #$FF                             ; fade out
    sta $0056
    rep #$30
    ldy #$0018
-   phy
    jsl $C098DD
    rep #$30
    ply
    dey
    bne -
    lda #$0001
    sta.l !Chosen
    jml $C08122

Sound:
    pha
    pea $0000
    pha
    jsl $C22CEC
    rep #$30
    pla
    pla
    pla
    rts

ClearText:
    ldx #$07FE
    lda #$0100
-   sta.l !TextMap,x
    dex #2
    bpl -
    rts

HideSprites:
    php
    sep #$20
    ldx #$01FC
    lda #$E0
-   sta $0301,x
    dex #4
    bpl -
    plp
    rts

RowCount:
    lda.l Config_Bonus
    beq +
    lda #$000E
    rts
+   lda #$000A
    rts

; puts the cursor on the first open level, unless it is on one already
FirstCursor:
    jsr RowCount
    sta.l !Tmp
    lda.l !Cursor
    cmp.l !Tmp
    bcs .search
    jsr IsOpen
    bne .ok
.search
    lda #$0000
-   sta.l !Cursor
    jsr IsOpen
    bne .ok
    lda.l !Cursor
    inc
    cmp #$000A
    bcc -
    lda #$0000
    sta.l !Cursor
.ok
    rts

NextRow:
    jsr RowCount
    sta.l !Tmp
    lda.l !Cursor
    inc
    cmp.l !Tmp
    bcc +
    lda #$0000
+   sta.l !Cursor
    rts

PreviousRow:
    lda.l !Cursor
    bne +
    jsr RowCount
+   dec
    sta.l !Cursor
    rts

; A = level. Returns A = 0 and Z set when it is closed
IsOpen:
    cmp #$0009
    beq .prideRock
    asl
    tax
    lda.l !Levels
    ora.l Config_Levels
    and.l Bits,x
    rts
.prideRock
    jsr CountClears
    cmp.l Config_Needed
    bcc .closed
    lda #$0001
    rts
.closed
    lda #$0000
    rts

; levels cleared, without Pride Rock
CountClears:
    phx
    lda.l !Clears
    ldx #$0000
    and #$01FF
-   beq .done
    lsr
    bcc +
    inx
+   cmp #$0000
    bra -
.done
    txa
    plx
    rts

; A = character, X = offset in the text map, advances X
Char:
    and #$00FF
    clc
    adc #!Attr
    sta.l !TextMap,x
    inx #2
    rts

; A = number below 100
Number:
    ldy #$0000
-   cmp #$000A
    bcc +
    sbc #$000A
    iny
    bra -
+   pha
    tya
    clc
    adc #$0030
    jsr Char
    pla
    clc
    adc #$0030
    jmp Char

; Y = address of a text in this bank, X = offset in the text map
Text:
    phb
    phk
    plb
-   lda $0000,y
    and #$00FF
    beq +
    jsr Char
    iny
    bra -
+   plb
    rts

DrawMenu:
    lda #$0000
    sta.l !Row
.row
    jsr DrawRow
    jsr RowCount
    sta.l !Tmp
    lda.l !Row
    inc
    sta.l !Row
    cmp.l !Tmp
    bcc .row

    ldx.w #(25*32+1)*2                   ; moves found
    ldy #$0000
.move
    phx
    tyx
    lda.l !Moves
    ora.l Config_Moves
    and.l Bits,x
    beq +
    lda.l MoveNames,x
+   plx
    phy
    cmp #$0000
    bne ++
    lda.w #Spaces
++  tay
    jsr Text
    ply
    iny #2
    cpy #$000A
    bcc .move
    rts

DrawRow:
    lda.l !Row
    asl #6
    clc
    adc.w #(10*32+1)*2
    tax
    lda.l !Row
    cmp.l !Cursor
    beq +
    lda #$0020
    bra ++
+   lda #$003E
++  jsr Char

    phx
    lda.l !Row
    asl
    tax
    lda.l LevelNames,x
    tay
    plx
    jsr Text

    lda.l !Row
    phx
    jsr IsOpen
    plx
    cmp #$0000
    bne .open
    lda.l !Row
    cmp #$0009
    beq .need
    ldy.w #TextLocked
    jmp Text
.need                                    ; Pride Rock: levels cleared and needed
    jsr CountClears
    jsr Number
    lda #$002F
    jsr Char
    lda.l Config_Needed
    jsr Number
    ldy.w #TextClears
    jmp Text

.open
    lda.l !Row
    cmp #$000A
    bcs .bonus
    jsr CountRow
    lda.l !Count
    jsr Number
    lda #$002F
    jsr Char
    phx
    lda.l !Row
    tax
    lda.l PickupCounts,x
    and #$00FF
    plx
    jsr Number
    phx
    lda.l !Row
    asl
    tax
    lda.l !Clears
    and.l Bits,x
    beq +
    plx
    ldy.w #TextDone
    jmp Text
+   plx
    ldy.w #TextOpen
    jmp Text

.bonus
    ldy.w #TextBest
    jsr Text
    phx
    lda.l !Row
    tax
    lda.l !BestBugs-10,x
    and #$00FF
    cmp #$0063
    bcc +
    lda #$0063
+   plx
    jmp Number

; pickups already collected in the level !Row
CountRow:
    phx
    lda #$0000
    sta.l !Count
    ldx #$0000
.next
    lda.l PickupTable,x
    and #$00FF
    cmp.l !Row
    bne .skip
    phx
    jsl PickupBit
    and.l !Pickups,x
    beq +
    lda.l !Count
    inc
    sta.l !Count
+   plx
.skip
    txa
    clc
    adc #$0006
    tax
    cpx #PickupTableEnd-PickupTable
    bcc .next
    plx
    rts

TextTitle: db "THE LION KING ARCHIPELAGO",0
TextHelp:  db "PAUSE, SELECT: LEAVE LEVEL",0
LevelNames:
    dw Name0,Name1,Name2,Name3,Name4,Name5,Name6,Name7,Name8,Name9,NameA,NameB,NameC,NameD
Name0: db "THE PRIDELANDS        ",0
Name1: db "CAN'T WAIT TO BE KING ",0
Name2: db "ELEPHANT GRAVEYARD    ",0
Name3: db "THE STAMPEDE          ",0
Name4: db "SIMBA'S EXILE         ",0
Name5: db "HAKUNA MATATA         ",0
Name6: db "SIMBA'S DESTINY       ",0
Name7: db "BE PREPARED           ",0
Name8: db "SIMBA'S RETURN        ",0
Name9: db "PRIDE ROCK            ",0
NameA: db "BUG TOSS              ",0
NameB: db "BUG HUNT I            ",0
NameC: db "BUG HUNT II           ",0
NameD: db "BUG HUNT III          ",0
TextLocked: db "-----  ",0
TextClears: db " ",0
TextDone:   db " *",0
TextOpen:   db "  ",0
TextBest:   db "   ",0
Spaces:     db "      ",0
MoveNames:  dw MoveA,MoveB,MoveC,MoveD,MoveE
MoveA: db "CLIMB ",0
MoveB: db "ROAR  ",0
MoveC: db "ROLL  ",0
MoveD: db "SLASH ",0
MoveE: db "THROW ",0
