.intel_syntax noprefix
# Private ABI: rax seed/array, rcx seed (array), rdx state pointer.
.section .text.rng_init,"ax"
 mov [rdx+40],rax
 mov r8,rax
 movabs r9,0x9e3779b97f4a7c15
 movabs r10,0xbf58476d1ce4e5b9
 movabs r11,0x94d049bb133111eb
 xor ecx,ecx
1:
 add r8,r9
 mov rax,r8
 mov rsi,rax
 shr rsi,30
 xor rax,rsi
 imul rax,r10
 mov rsi,rax
 shr rsi,27
 xor rax,rsi
 imul rax,r11
 mov rsi,rax
 shr rsi,31
 xor rax,rsi
 mov [rdx+rcx*8],rax
 inc ecx
 cmp ecx,4
 jb 1b
 mov qword ptr [rdx+32],1
 mov rax,[rdx+40]
 ret
.section .text.rng_step,"ax"
 mov r8,[rdx]
 mov r9,[rdx+8]
 mov r10,[rdx+16]
 mov r11,[rdx+24]
 lea rax,[r8+r11]
 rol rax,23
 add rax,r8
 mov rcx,r9
 shl rcx,17
 xor r10,r8
 xor r11,r9
 xor r9,r10
 xor r8,r11
 xor r10,rcx
 rol r11,45
 mov [rdx],r8
 mov [rdx+8],r9
 mov [rdx+16],r10
 mov [rdx+24],r11
 shr rax,1
 ret
.section .text.rng_seed_global,"ax"
 lea rdx,[rip+rng_state]
 jmp rng_init
.section .text.rng_reset_global,"ax"
 lea rdx,[rip+rng_state]
 cmp qword ptr [rdx+32],0
 jne 1f
 rdtsc
 shl rdx,32
 or rax,rdx
 lea rdx,[rip+rng_state]
 jmp rng_init
1: mov rax,[rdx+40]
 jmp rng_init
.section .text.rng_draw_global,"ax"
 lea rdx,[rip+rng_state]
 cmp qword ptr [rdx+32],0
 jne 1f
 call rng_reset_global
 lea rdx,[rip+rng_state]
1: jmp rng_step
.section .text.rng_init_array,"ax"
 cmp qword ptr [rax],6
 jne bounds
 lea rdx,[rax+8]
 mov rax,rcx
 jmp rng_init
.section .text.rng_draw_array,"ax"
 cmp qword ptr [rax],6
 jne bounds
 lea rdx,[rax+8]
 jmp rng_step
.section .text.rng_reset_array,"ax"
 cmp qword ptr [rax],6
 jne bounds
 lea rdx,[rax+8]
 mov rax,[rdx+40]
 jmp rng_init
