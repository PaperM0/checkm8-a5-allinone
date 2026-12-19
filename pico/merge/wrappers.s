.syntax unified
.thumb

.thumb_func
.global wrap8942
wrap8942:
    push {r4, lr}
    mov r4, r0
    ldr r3, =0x100068e4
    adds r3, #1
    blx r3
    ldr r1, =0x3402C1A8
    ldr r2, =0x120
    adds r2, r4, r2
    str r1, [r2]
    ldr r1, =0x0000056F
    ldr r2, =0x268
    adds r2, r4, r2
    str r1, [r2]
    ldr r1, =0x000060A1
    ldr r2, =0x26C
    adds r2, r4, r2
    str r1, [r2]
    ldr r1, =0x00007609
    ldr r2, =0x270
    adds r2, r4, r2
    str r1, [r2]
    mov r0, r4
    pop {r4, pc}
    .ltorg

.thumb_func
.global wrap8945
wrap8945:
    push {r4, lr}
    mov r4, r0
    ldr r3, =0x100068e4
    adds r3, #1
    blx r3
    ldr r1, =0x3402C1B4
    ldr r2, =0x120
    adds r2, r4, r2
    str r1, [r2]
    ldr r1, =0x00006C45
    ldr r2, =0x268
    adds r2, r4, r2
    str r1, [r2]
    ldr r1, =0x00005E81
    ldr r2, =0x26C
    adds r2, r4, r2
    str r1, [r2]
    ldr r1, =0x000072F5
    ldr r2, =0x270
    adds r2, r4, r2
    str r1, [r2]
    mov r0, r4
    pop {r4, pc}
    .ltorg
