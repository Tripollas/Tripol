# RAX: a NUL-terminated source. Return -1 for valid UTF-8 or the byte offset
# of an ill-formed sequence. Aligned ASCII scans stay within readable pages.
.section .text.source_utf8_error,"ax"
 mov rdi,rax
 mov r8,rax
 pxor xmm2,xmm2
.utf_align:
 test r8b,15
 jz .utf_block
.utf_scalar:
 movzx eax,byte ptr [r8]
 test al,al
 jz .utf_valid
 jns .utf_ascii
 cmp al,0xc2
 jb .utf_invalid
 mov r9d,1
 cmp al,0xdf
 jbe .utf_tail
 mov r9d,2
 cmp al,0xef
 jbe .utf_second
 mov r9d,3
 cmp al,0xf4
 ja .utf_invalid
.utf_second:
 movzx edx,byte ptr [r8+1]
 cmp al,0xe0
 jne .utf_ed
 cmp dl,0xa0
 jb .utf_invalid
.utf_ed:
 cmp al,0xed
 jne .utf_f0
 cmp dl,0xa0
 jae .utf_invalid
.utf_f0:
 cmp al,0xf0
 jne .utf_f4
 cmp dl,0x90
 jb .utf_invalid
.utf_f4:
 cmp al,0xf4
 jne .utf_tail
 cmp dl,0x90
 jae .utf_invalid
.utf_tail:
 mov ecx,1
.utf_continuation:
 mov al,[r8+rcx]
 and al,0xc0
 cmp al,0x80
 jne .utf_invalid
 inc ecx
 cmp ecx,r9d
 jbe .utf_continuation
 add r8,rcx
 jmp .utf_align
.utf_ascii:
 inc r8
 jmp .utf_align
.utf_block:
 movdqa xmm0,[r8]
 movdqa xmm1,xmm0
 pcmpeqb xmm1,xmm2
 por xmm0,xmm1
 pmovmskb eax,xmm0
 test eax,eax
 jnz .utf_special
 add r8,16
 jmp .utf_block
.utf_special:
 bsf eax,eax
 add r8,rax
 jmp .utf_scalar
.utf_invalid:
 mov rax,r8
 sub rax,rdi
 ret
.utf_valid:
 mov rax,-1
 ret
