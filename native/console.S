# Shared Windows console transport. Generated code passes RSI=bytes, RDX=length
# and R8D=1 (stdout) or 2 (stderr). Each Win64 call has shadow space.
.section .text.console_write,"ax"
 test rdx,rdx
 jz .cw_empty
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,2208
 mov [rsp+56],rsi
 mov [rsp+64],rdx
 mov ecx,-10
 sub ecx,r8d
 call qword ptr [rip+iat0]
 test rax,rax
 jz .cw_fail
 cmp rax,-1
 je .cw_fail
 mov [rsp+72],rax
 mov rcx,rax
 lea rdx,[rsp+80]
 call qword ptr [rip+iat114]   # GetConsoleMode
 test eax,eax
 jnz .cw_convert
.cw_file:
 mov rcx,[rsp+72]
 mov rdx,[rsp+56]
 mov r8d,0x7fffffff
 cmp r8,[rsp+64]
 cmova r8,[rsp+64]
 lea r9,[rsp+84]
 mov qword ptr [rsp+32],0
 call qword ptr [rip+iat1]     # WriteFile
 test eax,eax
 jz .cw_fail
 mov eax,[rsp+84]
 test eax,eax
 jz .cw_fail
 add [rsp+56],rax
 sub [rsp+64],rax
 jnz .cw_file
 jmp .cw_done
.cw_convert:
 mov r8,[rsp+56]
 mov r9,[rsp+64]
 cmp r9,1024
 jbe .cw_convert_size
 mov r9d,1024
 # A valid UTF-8 sequence can straddle the edge by at most three bytes.
 # Limit the scan even when runtime input contains malformed UTF-8.
.cw_edge:
 mov al,[r8+r9]
 and al,0xc0
 cmp al,0x80
 jne .cw_convert_size
 dec r9d
 cmp r9d,1020
 ja .cw_edge
 mov r9d,1024
.cw_convert_size:
 mov [rsp+88],r9
 mov ecx,65001
 mov edx,8                     # MB_ERR_INVALID_CHARS
 lea rax,[rsp+128]
 mov [rsp+32],rax
 mov qword ptr [rsp+40],1024
 call qword ptr [rip+iat116]   # MultiByteToWideChar
 test eax,eax
 jnz .cw_wide_setup
 # Windows substitutes U+FFFD for malformed UTF-8 at a console. A pipe
 # or file receives the original bytes, including malformed sequences.
 mov ecx,65001
 xor edx,edx
 mov r8,[rsp+56]
 mov r9,[rsp+88]
 lea rax,[rsp+128]
 mov [rsp+32],rax
 mov qword ptr [rsp+40],1024
 call qword ptr [rip+iat116]
 test eax,eax
 jz .cw_fail
.cw_wide_setup:
 mov [rsp+96],eax
 lea rax,[rsp+128]
 mov [rsp+104],rax
.cw_wide:
 mov rcx,[rsp+72]
 mov rdx,[rsp+104]
 mov r8d,[rsp+96]
 lea r9,[rsp+84]
 mov qword ptr [rsp+32],0
 call qword ptr [rip+iat115]   # WriteConsoleW
 test eax,eax
 jz .cw_fail
 mov eax,[rsp+84]
 test eax,eax
 jz .cw_fail
 lea rdx,[rax+rax]
 add [rsp+104],rdx
 sub [rsp+96],eax
 jnz .cw_wide
 mov rax,[rsp+88]
 add [rsp+56],rax
 sub [rsp+64],rax
 jnz .cw_convert
.cw_done:
 mov eax,1
 leave
 ret
.cw_fail:
 xor eax,eax
 leave
 ret
.cw_empty:
 mov eax,1
 ret

# RAX: the caller's 4,098-byte buffer. Return the byte count, -2 for redirected
# input or -1 for malformed input or an I/O error. LF is consumed, CR retained
# for the common line handler. Reading a UTF-16 unit at a time permits repeated
# reads in cooked and raw modes without taking bytes from the following line.
.section .text.console_read_line,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,144
 mov [rsp+64],rax
 mov qword ptr [rsp+72],0
 mov ecx,-10
 call qword ptr [rip+iat0]
 mov [rsp+80],rax
 mov rcx,rax
 lea rdx,[rsp+88]
 call qword ptr [rip+iat114]
 test eax,eax
 jz .cr_redirected
.cr_next:
 lea rdx,[rsp+104]
 call .cr_unit
 cmp eax,-1
 je .cr_fail
 test eax,eax
 jz .cr_done
 movzx eax,word ptr [rsp+104]
 cmp eax,10
 je .cr_done
 test eax,eax
 jz .cr_fail
 mov r9d,1
 cmp eax,0xd800
 jb .cr_convert
 cmp eax,0xdbff
 ja .cr_convert
 lea rdx,[rsp+106]
 call .cr_unit
 cmp eax,1
 jne .cr_fail
 mov r9d,2
.cr_convert:
 mov ecx,65001
 mov edx,0x80                  # WC_ERR_INVALID_CHARS
 lea r8,[rsp+104]
 lea rax,[rsp+112]
 mov [rsp+32],rax
 mov qword ptr [rsp+40],4
 mov qword ptr [rsp+48],0
 mov qword ptr [rsp+56],0
 call qword ptr [rip+iat95]    # WideCharToMultiByte
 test eax,eax
 jz .cr_fail
 mov rcx,[rsp+72]
 lea rdx,[rcx+rax]
 cmp rdx,4096
 jbe .cr_copy
 cmp rdx,4097
 jne .cr_fail
 cmp byte ptr [rsp+112],13
 jne .cr_fail
.cr_copy:
 mov [rsp+72],rdx
 mov rdi,[rsp+64]
 add rdi,rcx
 lea rsi,[rsp+112]
 mov ecx,eax
 cld
 rep movsb
 jmp .cr_next
.cr_done:
 mov rax,[rsp+72]
 leave
 ret
.cr_redirected:
 mov rax,-2
 leave
 ret
.cr_fail:
 mov rax,-1
 leave
 ret
.cr_unit:
 # Account for the return address before making the Win64 call.
 sub rsp,40
 mov rcx,[rsp+128]
 mov r8d,1
 lea r9,[rsp+140]
 mov qword ptr [rsp+32],0
 call qword ptr [rip+iat117]   # ReadConsoleW
 test eax,eax
 jz .cr_unit_fail
 mov eax,[rsp+140]
 add rsp,40
 ret
.cr_unit_fail:
 add rsp,40
 mov eax,-1
 ret
