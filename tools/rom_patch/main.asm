; The Lion King (USA) for Archipelago. Assemble with asar, see build_patch.py
hirom

; --- battery save, 8 KB at $30:6000
!Key        = $306000   ; 8 bytes
!Pickups    = $306008   ; 16 bytes, one bit for each entry of PickupTable
!Clears     = $306018   ; word, one bit for each level
!BestBugs   = $30601A   ; 4 bytes, most bugs caught in each bonus stage
!Received   = $30601E   ; word, items the game has taken from the mailbox
!Deaths     = $306020   ; word
!Current    = $306022   ; word, level being played, $FF in the level select
!Mailbox    = $306024   ; word, written by the client, 0 when empty
!DeathIn    = $306026   ; word, written by the client
!MsgFlag    = $306028   ; word, written by the client when MsgText is ready
!MsgTimer   = $30602A   ; word
!Levels     = $30602C   ; word, written by the client: levels found
!Moves      = $30602E   ; word, written by the client: 1 climb, 2 roar, 4 roll, 8 slash, 16 throw
!Reds       = $306030   ; word, written by the client: health upgrades found
!Blues      = $306032   ; word, written by the client: roar upgrades found
!MsgText    = $306034   ; 40 bytes
; private
!ToMenu     = $306060   ; word, skip the title screen and open the level select
!Leaving    = $306062   ; word, level left from the pause menu
!NoCount    = $306064   ; word, the next death came from someone else
!FlipTimer  = $306066   ; word
!Cursor     = $306068   ; word
!Row        = $30606A
!Tmp        = $30606C
!Tmp2       = $30606E
!Count      = $306070
!Refresh    = $306072
!Held       = $306076
!Repeat     = $306078
!Chosen     = $30607A   ; word, the level select is done
!SaveInit   = $306074   ; word, $4C4B once the save is set up

; --- the game's memory
!Obj        = $0068
!Player     = $006E
!Result     = $A68E
!LevelPtr   = $00DF
!Level      = $7FFF9E
!Lives      = $7FFFAA
!Continues  = $7FFFA8
!MaxHealth  = $7FFFAC
!MaxRoar    = $7FFFAE
!Health     = $7E2004
!Roar       = $7E2002
!EndFlag    = $7EA692
!Logos      = $057B
!Title      = $05AB
!Ending     = $07A9
!TextMap    = $7F8000

; ============================================================ hooks
org $C08122 : rep #$30 : jsl LoadLevel
org $C08934 : jsl EveryFrame
org $C0894C : jsl LevelDone : nop #2
org $C0898D : jsl BonusDone : nop #4
org $C089B7 : jsl Died
org $C0B424 : jsl FilterButtons : nop #2
org $C0D45D : jsl ScarDefeated : nop #2
org $C3064B : jsl FilterClimb : nop
org $C30AEE : jsl FilterClimb : nop
org $C334D6 : jsl FilterRoll : nop #2
org $C33961 : jsl FilterRoll : nop #2
org $C38092 : jsl FilterThrow
org $C46787 : nop #4                     ; no demo on the title screen

org $C1C58B : bra $05                    ; no room for a sprite: the original hangs here on purpose, go on instead

org $C55093 : jsl Collected              ; health
org $C550E6 : jsl Collected              ; full health
org $C55157 : jsl Collected              ; roar upgrade, no longer works by itself
org $C5523C : jsl Collected              ; health upgrade, the same
org $C5571A : jsl Collected              ; extra life
org $C55976 : jsl Collected              ; circle of life
org $C559BA : nop #6 : jsl Collected     ; bug hunt
org $C55A04 : nop #6 : jsl Collected     ; bug toss
org $C55781 : jsl ReachedCheckpoint
org $C5586E : jsl ReachedCheckpoint

org $C3BA40 : dl !MsgText                ; text $4D, unused in the original game

; ============================================================ new code
org $F00000

; Runs before any level loads. A, X and Y are 16 bits wide, and the game resets the stack right after.
LoadLevel:
    php
    jsl SetUpSave
    lda.l !Chosen
    bne .pass
    lda.l !LevelPtr
    cmp #!Title
    bne .pass
    jml LevelSelect
.pass
    lda #$0000
    sta.l !Chosen
    lda.l !Level
    sta.l !Current
    plp
    lda.l !Level
    rtl

SetUpSave:
    php
    rep #$30
    ldx #$0006
-   lda.l Config_Key,x
    cmp.l !Key,x
    bne .wipe
    dex #2
    bpl -
    lda.l !SaveInit
    cmp #$4C4B
    beq .done
.wipe
    ldx #$00FE
    lda #$0000
-   sta.l !Key,x
    dex #2
    bpl -
    ldx #$0006
-   lda.l Config_Key,x
    sta.l !Key,x
    dex #2
    bpl -
    lda #$4C4B
    sta.l !SaveInit
.done
    plp
    rtl

; Once per frame, also while paused. 16 bit A, 8 bit X and Y, direct page and data bank 0.
EveryFrame:
    php
    phb
    rep #$30
    jsl SetUpSave
    lda.l !LevelPtr
    cmp #!Logos
    bne +
    jmp .logos
+   cmp #!Title
    bne +
    jmp .title
+   lda.l !Level
    sta.l !Current

    lda.l !Level
    cmp #$000A
    bcs .bonus
    jsl ApplyUpgrades
    jsl LeaveLevel
    lda.l $7E0A89                        ; paused
    bne .end
    jsl TakeItem
    jsl TakeDeath
    jsl FlipBack
    jsl ShowMessage
    bra .end

.bonus
    cmp #$000E
    bcs .end
    jsl LeaveLevel
    jsl CountBugs
.end
    plb
    plp
    lda.l !EndFlag
    rtl

.logos
    lda #$00FF
    sta.l !Current
    lda.l !ToMenu
    beq .end
    lda.l $7E0076                        ; cut the waiting between the logos short
    beq .end
    tax
    lda.l $7E002C,x
    cmp #$0400
    bcs .end
    cmp #$0002
    bcc .end
    lda #$0001
    sta.l $7E002C,x
    bra .end

.title
    lda #$00FF
    sta.l !Current
    lda.l !ToMenu
    beq .end
    jml LevelSelect

; ------------------------------------------------------------ levels begin and end

; A = health and roar the player should have
ApplyUpgrades:
    lda.l !Reds
    asl
    clc
    adc #$0004
    cmp #$000D
    bcc +
    lda #$000C
+   sta.l !MaxHealth
    lda.l !Blues
    asl #3
    clc
    adc #$0010
    cmp #$0041
    bcc +
    lda #$0040
+   sta.l !MaxRoar
    rtl

; SELECT while paused leaves the level
LeaveLevel:
    lda.l $7E0A89
    beq .no
    lda.l $7E005A
    and #$2000
    beq .no
    lda #$0000
    sta.l $7E0A89
    sta.l $7E0A8B
    lda #$0001
    sta.l !Leaving
    sta.l !EndFlag
.no
    rtl

; Instead of going to the next level. 16 bit A, 8 bit X and Y
LevelDone:
    php
    rep #$30
    lda.l !Level
    cmp #$000A
    bcs .menu
    tax
    lda.l !Leaving
    bne .menu
    jsl SetClear
.menu
    lda #$0000
    sta.l !Leaving
    jsl BackToMenu
    plp
    rtl

; X = level
SetClear:
    txa
    asl
    tax
    lda.l Bits,x
    ora.l !Clears
    sta.l !Clears
    rtl

BackToMenu:
    lda #$0001
    sta.l !ToMenu
    lda #$000E
    sta.l !Level
    rtl

BonusDone:
    php
    rep #$30
    jsl CountBugs
    lda #$0000
    sta.l !Leaving
    jsl BackToMenu
    plp
    rtl

; The ending starts. The first two instructions were in the original code
ScarDefeated:
    php
    rep #$30
    phx
    lda #$0000
    sta.l $7E0A89
    sta.l $7E0A8B
    lda.l !Level
    cmp #$0009
    bne +
    tax
    jsl SetClear
+   plx
    plp
    rtl

; keeps the highest number of bugs caught in this bonus stage
CountBugs:
    lda.l !Level
    cmp #$000A
    bcc .no
    cmp #$000E
    bcs .no
    sec
    sbc #$000A
    tay
    lda.l $7E006E
    beq .no
    tax
    lda.l $7E001E,x
    cmp #$0100
    bcs .no
    pha
    tyx
    sep #$20
    lda $01,s
    cmp.l !BestBugs,x
    bcc +
    sta.l !BestBugs,x
+   rep #$20
    pla
.no
    rtl

; ------------------------------------------------------------ dying

Died:
    rep #$30
    lda.l !NoCount
    bne .other
    lda.l !Deaths
    inc
    sta.l !Deaths
.other
    lda #$0000
    sta.l !NoCount
    sta.l !DeathIn
    sep #$10
    rep #$20
    rtl

TakeDeath:
    lda.l !DeathIn
    beq .no
    lda.l !Health
    beq .no
    bmi .no
    lda #$0001
    sta.l !NoCount
    lda #$0000
    sta.l !DeathIn
    sta.l !Health
.no
    rtl

; ------------------------------------------------------------ items

TakeItem:
    lda.l !Mailbox
    beq .no
    lda.l !Health
    beq .no
    bmi .no
    lda.l !Mailbox
    cmp #$000A
    bcs .taken
    asl
    tax
    jsr (.effects,x)
.taken
    lda.l !Received
    inc
    sta.l !Received
    lda #$0000
    sta.l !Mailbox
.no
    rtl

.effects
    dw .nothing, .life, .snack, .meal, .energy, .spider, .fly, .flip, .continue, .nothing

.nothing
    rts
.life
    lda.l !Lives
    inc
    cmp #$0009
    bcc +
    lda #$0008
+   sta.l !Lives
    php
    sep #$10
    jsl $C001B5                          ; redraw the number of lives
    plp
    rts
.snack
    lda.l !Health
    clc
    adc #$0004
    sta.l !Health
    rts
.meal
    lda.l !MaxHealth
    sta.l !Health
    rts
.energy
    lda.l !MaxRoar
    sta.l !Roar
    rts
.spider                                  ; never the last bit of health
    lda.l !Health
    cmp #$0003
    bcs +
    lda #$0003
+   sec
    sbc #$0002
    sta.l !Health
    rts
.fly
    lda #$0000
    sta.l !Roar
    rts
.flip
    lda.l !FlipTimer
    bne +
    jsr Flip
+   lda #$0384                           ; 15 seconds
    sta.l !FlipTimer
    rts
.continue
    lda.l !Continues
    inc
    cmp #$000A
    bcc +
    lda #$0009
+   sta.l !Continues
    rts

; turns the player's sprite over
Flip:
    lda.l $7E006E
    beq .no
    tax
    lda.l $7E000C,x
    beq .no
    tax
    lda.l $7E0008,x
    eor #$0080
    sta.l $7E0008,x
.no
    rts

FlipBack:
    lda.l !FlipTimer
    beq .no
    dec
    sta.l !FlipTimer
    bne .no
    jsr Flip
.no
    rtl

; Collected: a pickup is about to vanish. Called in place of the game's "remove this object".
; The original game frees a sprite twice when a pickup is touched in the frame it appears in, so forget the sprite here.
Collected:
    jsl Record
    jsl $C0AC84
    phx
    lda.l $7E0068
    tax
    lda #$0000
    sta.l $7E000C,x
    plx
    rtl

; called in place of the sound effect
ReachedCheckpoint:
    jsl Record
    jml $C22CEC

; Finds the current object in PickupTable and sets its bit
Record:
    php
    phb
    rep #$30
    pha
    phx
    phy
    lda.l !Level
    sta.l !Tmp
    lda.l $7E0068
    tax
    lda.l $7E0044,x
    and #$00FF
    xba
    ora.l !Tmp
    sta.l !Tmp                           ; level and object number as in the table
    txy
    ldx #$0000
.next
    lda.l PickupTable,x
    cmp.l !Tmp
    bne .skip
    xba
    and #$00FF                           ; there is only one of each of these in a level, and they may move
    cmp #$0028
    beq .found
    cmp #$0029
    beq .found
    cmp #$0088
    beq .found
    phx
    tyx
    lda.l $7E005C,x                      ; where the level put it
    plx
    cmp.l PickupTable+2,x
    bne .skip
    phx
    tyx
    lda.l $7E005E,x
    plx
    cmp.l PickupTable+4,x
    beq .found
.skip
    txa
    clc
    adc #$0006
    tax
    cpx #PickupTableEnd-PickupTable
    bcc .next
    bra .out
.found
    jsl PickupBit
    ora.l !Pickups,x
    sta.l !Pickups,x
.out
    ply
    plx
    pla
    plb
    plp
    rtl

; X = offset in PickupTable. Returns X = offset in the save, A = mask
PickupBit:
    txa
    ldx #$0000
-   cmp #$0060                           ; 16 entries
    bcc +
    sec
    sbc #$0060
    inx #2
    bra -
+   sta.l !Tmp2
    phx
    ldx #$0000
    cmp #$0000
-   beq +
    sec
    sbc #$0006
    php
    inx #2
    plp
    bra -
+   lda.l Bits,x
    plx
    rtl

; ------------------------------------------------------------ moves

FilterButtons:
    lda.l !Level
    cmp #$000A
    bcs .done
    lda.l !LevelPtr
    cmp #!Title
    beq .done
    cmp #!Ending                         ; the king always roars
    beq .done
    lda.l !Moves
    ora.l Config_Moves
    bit #$0002
    bne +
    lda #$0080
    trb $0062
    lda.l !Moves
    ora.l Config_Moves
+   bit #$0008
    bne .done
    lda #$4040
    trb $0062
.done
    stz $0064
    lda $0A63
    rtl

FilterClimb:
    lda.l !Moves
    ora.l Config_Moves
    and #$0001
    beq +
    lda $A68E
+   sta $22
    rtl

FilterRoll:
    lda.l !Moves
    ora.l Config_Moves
    and #$0004
    beq +
    lda $0062
    and #$0400
+   rtl

FilterThrow:
    sta $22
    lda.l !Moves
    ora.l Config_Moves
    and #$0010
    beq +
    lda $22
+   sta $22
    rtl

; ------------------------------------------------------------ messages, drawn like the names of the levels

ShowMessage:
    lda.l !MsgTimer
    beq +
    dec
    sta.l !MsgTimer
    rtl
+   lda.l !MsgFlag
    beq .no
    lda.l $7E17DB                        ; the letters' list is in use
    cmp #$17DD
    bne .no
    lda #$0000
    sta.l !MsgFlag
    lda #$00B4
    sta.l !MsgTimer

    lda.l $7EE1A7                        ; forget the letters of the last text in the sprite cache
    beq .forgotten
    tay
    ldx #$0000
.entry
    lda.l $7EE1C1,x
    cmp #$17DD
    bne +
    lda #$0001
    sta.l $7EE1C1,x
+   txa
    clc
    adc #$000C
    tax
    dey
    bne .entry
.forgotten

    php
    phb
    phd
    lda #$0000
    tcd
    sep #$10
    ldx #$7E
    phx
    plb
    lda $68
    pha
    lda #$88CB                           ; the object that shows a level's name
    sta $8E
    ldx #$C5
    stx $90
    phk
    pea.w .back-1
    pea.w $C06972-1                      ; an RTL in the game's code
    jml $C0AAFD
.back
    rep #$20
    sep #$10
    ldy #$34
    lda #$0002
    sta ($68),y
    ldy #$36
    lda #$0000
    sta ($68),y
    ldy #$2E
    lda #$004D
    sta ($68),y
    pla
    sta $68
    pld
    plb
    plp
.no
    rtl

incsrc "menu.asm"

; ============================================================ data
Bits:
    dw $0001,$0002,$0004,$0008,$0010,$0020,$0040,$0080
    dw $0100,$0200,$0400,$0800,$1000,$2000,$4000,$8000

incsrc "pickups.asm"

; written for each seed
org $F0FF00
Config_Key:     db "NO SEED!"
Config_Levels:  dw $0001                 ; levels open from the start
Config_Moves:   dw $0000                 ; moves known from the start
Config_Needed:  dw $0006                 ; levels to clear before Pride Rock opens
Config_Bonus:   dw $0001                 ; 1: the bonus stages are in the level select

; ============================================================ header
org $C0FFB0 : db "61ALKE",0,0,0,0,0,0,0,0,0,0
org $C0FFC0 : db "LION KING ARCHIPELAGO"
org $C0FFD5 : db $31,$02,$0C,$03,$01,$33,$00
org $FFFFFF : db $00
