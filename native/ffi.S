# Foreign library handles remain owned by the caller. Require an explicit path.
.section .text.ffi_open_linux,"ax"
 cmp byte ptr [rax],'/'
 jne .ffi_bad_linux
 mov rdi,rax
 mov esi,2                    # RTLD_NOW | RTLD_LOCAL
 push rbp
 mov rbp,rsp
 and rsp,-16
 call qword ptr [rip+ffi_dyn_open]
 leave
 ret
.ffi_bad_linux:
 xor eax,eax
 ret

.section .text.ffi_symbol_linux,"ax"
 test rax,rax
 jz .ffi_no_symbol_linux
 cmp byte ptr [rcx],0
 je .ffi_no_symbol_linux
 mov rdi,rax
 mov rsi,rcx
 push rbp
 mov rbp,rsp
 and rsp,-16
 call qword ptr [rip+ffi_dyn_symbol]
 leave
 ret
.ffi_no_symbol_linux:
 xor eax,eax
 ret

.section .text.ffi_close_linux,"ax"
 test rax,rax
 jz .ffi_no_close_linux
 mov rdi,rax
 push rbp
 mov rbp,rsp
 and rsp,-16
 call qword ptr [rip+ffi_dyn_close]
 test eax,eax
 sete al
 movzx eax,al
 leave
 ret
.ffi_no_close_linux:
 xor eax,eax
 ret

.section .text.ffi_open_windows,"ax"
 # Drive-qualified absolute UTF-8 path. DLL search is confined to the
 # library's own directory and System32. No current-directory dependency.
 movzx edx,byte ptr [rax]
 or dl,32
 cmp dl,'a'
 jb .ffi_no_open
 cmp dl,'z'
 ja .ffi_no_open
 cmp byte ptr [rax+1],':'
 jne .ffi_no_open
 cmp byte ptr [rax+2],92
 je .ffi_convert_path
 cmp byte ptr [rax+2],'/'
 jne .ffi_no_open
.ffi_convert_path:
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,80
 mov [rsp+48],rax
 mov ecx,65001
 mov edx,8
 mov r8,rax
 mov r9d,-1
 mov qword ptr [rsp+32],0
 mov qword ptr [rsp+40],0
 call qword ptr [rip+iat116]   # MultiByteToWideChar
 test eax,eax
 jz .ffi_open_fail
 mov [rsp+56],eax
 add eax,eax
 call alloc
 mov [rsp+64],rax
 mov ecx,65001
 mov edx,8
 mov r8,[rsp+48]
 mov r9d,-1
 mov [rsp+32],rax
 mov eax,[rsp+56]
 mov [rsp+40],rax
 call qword ptr [rip+iat116]
 test eax,eax
 jz .ffi_open_fail
 mov rcx,[rsp+64]
 xor edx,edx
 mov r8d,0x900
 call qword ptr [rip+iat120]   # LoadLibraryExW
 leave
 ret
.ffi_open_fail:
 leave
.ffi_no_open:
 xor eax,eax
 ret

.section .text.ffi_symbol_windows,"ax"
 test rax,rax
 jz .ffi_no_symbol_windows
 cmp byte ptr [rcx],0
 je .ffi_no_symbol_windows
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,32
 mov rdx,rcx
 mov rcx,rax
 call qword ptr [rip+iat121]   # GetProcAddress
 leave
 ret
.ffi_no_symbol_windows:
 xor eax,eax
 ret

.section .text.ffi_close_windows,"ax"
 test rax,rax
 jz .ffi_no_close_windows
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,32
 mov rcx,rax
 call qword ptr [rip+iat122]   # FreeLibrary
 test eax,eax
 setne al
 movzx eax,al
 leave
 ret
.ffi_no_close_windows:
 xor eax,eax
 ret

.section .text.ffi_thread_id_linux,"ax"
 mov eax,186                  # gettid
 syscall
 ret

.section .text.ffi_thread_id_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,32
 call qword ptr [rip+iat123]   # GetCurrentThreadId
 mov eax,eax
 leave
 ret

# rax=UTF-8. Return arena-owned, NUL-terminated UTF-16LE for a borrowed C argument.
.section .text.ffi_encode_utf16,"ax"
 push rbp
 mov rbp,rsp
 sub rsp,32
 mov [rbp-8],rax
 call strlen
 cmp rax,65535
 ja .encode_utf16_invalid
 mov [rbp-16],rax
 lea rax,[rax*2+2]
 call alloc
 mov [rbp-24],rax
 mov rdi,rax
 mov rsi,[rbp-8]
 mov r11,[rbp-16]
 add r11,rsi
.encode_utf16_loop:
 cmp rsi,r11
 je .encode_utf16_done
 movzx eax,byte ptr [rsi]
 inc rsi
 cmp eax,128
 jb .encode_utf16_word
 cmp eax,0xc2
 jb .encode_utf16_invalid
 mov r8d,1
 mov r9d,0x80
 cmp eax,0xe0
 jb .encode_utf16_two
 mov r8d,2
 mov r9d,0x800
 cmp eax,0xf0
 jb .encode_utf16_three
 cmp eax,0xf4
 ja .encode_utf16_invalid
 mov r8d,3
 mov r9d,0x10000
 and eax,7
 jmp .encode_utf16_cont
.encode_utf16_two:
 and eax,31
 jmp .encode_utf16_cont
.encode_utf16_three:
 and eax,15
.encode_utf16_cont:
 cmp rsi,r11
 jae .encode_utf16_invalid
 movzx edx,byte ptr [rsi]
 inc rsi
 mov ecx,edx
 and ecx,0xc0
 cmp ecx,0x80
 jne .encode_utf16_invalid
 and edx,63
 shl eax,6
 or eax,edx
 dec r8d
 jnz .encode_utf16_cont
 cmp eax,r9d
 jb .encode_utf16_invalid
 cmp eax,0x10ffff
 ja .encode_utf16_invalid
 cmp eax,0xd800
 jb .encode_utf16_word
 cmp eax,0xdfff
 jbe .encode_utf16_invalid
 cmp eax,0xffff
 jbe .encode_utf16_word
 sub eax,0x10000
 mov edx,eax
 shr edx,10
 or edx,0xd800
 mov [rdi],dx
 add rdi,2
 and eax,0x3ff
 or eax,0xdc00
.encode_utf16_word:
 mov [rdi],ax
 add rdi,2
 jmp .encode_utf16_loop
.encode_utf16_done:
 mov word ptr [rdi],0
 mov rax,[rbp-24]
 leave
 ret
.encode_utf16_invalid:
 leave
 mov eax,130
 jmp guard_raise

# rax=foreign pointer, rcx=readable UTF-16 code units, excluding any terminator.
# Copy to owned UTF-8 and reject invalid scalars and embedded NUL.
.section .text.ffi_read_utf16,"ax"
 push rbp
 mov rbp,rsp
 sub rsp,32
 cmp rcx,65535
 ja .read_utf16_invalid
 test rcx,rcx
 jz .read_utf16_allocate
 test rax,rax
 jz .read_utf16_invalid
 lea rdx,[rax+rcx*2]
 cmp rdx,rax
 jbe .read_utf16_invalid
.read_utf16_allocate:
 mov [rbp-8],rax
 mov [rbp-16],rcx
 lea rax,[rcx+rcx*2+1]
 mov edx,65536
 cmp rax,rdx
 cmova rax,rdx
 call alloc
 mov [rbp-24],rax
 mov rdi,rax
 mov rsi,[rbp-8]
 mov r11,[rbp-16]
 lea r11,[rsi+r11*2]
 lea r10,[rax+65535]
.read_utf16_loop:
 cmp rsi,r11
 je .read_utf16_done
 movzx eax,word ptr [rsi]
 add rsi,2
 test eax,eax
 jz .read_utf16_invalid
 cmp eax,0x80
 jb .read_utf16_single
 cmp eax,0x800
 jb .read_utf16_two
 cmp eax,0xd800
 jb .read_utf16_three
 cmp eax,0xdfff
 ja .read_utf16_three
 cmp eax,0xdbff
 ja .read_utf16_invalid
 cmp rsi,r11
 jae .read_utf16_invalid
 movzx edx,word ptr [rsi]
 add rsi,2
 sub edx,0xdc00
 cmp edx,0x3ff
 ja .read_utf16_invalid
 sub eax,0xd800
 shl eax,10
 lea eax,[rax+rdx+0x10000]
 lea rdx,[rdi+4]
 cmp rdx,r10
 ja .read_utf16_invalid
 mov edx,eax
 shr edx,18
 or edx,0xf0
 mov [rdi],dl
 inc rdi
 mov edx,eax
 shr edx,12
 and edx,0x3f
 or edx,0x80
 jmp .read_utf16_tail_two
.read_utf16_three:
 lea rdx,[rdi+3]
 cmp rdx,r10
 ja .read_utf16_invalid
 mov edx,eax
 shr edx,12
 or edx,0xe0
.read_utf16_tail_two:
 mov [rdi],dl
 inc rdi
 mov edx,eax
 shr edx,6
 and edx,0x3f
 or edx,0x80
 jmp .read_utf16_tail
.read_utf16_two:
 lea rdx,[rdi+2]
 cmp rdx,r10
 ja .read_utf16_invalid
 mov edx,eax
 shr edx,6
 or edx,0xc0
.read_utf16_tail:
 mov [rdi],dl
 inc rdi
 and eax,0x3f
 or eax,0x80
 jmp .read_utf16_byte
.read_utf16_single:
 cmp rdi,r10
 jae .read_utf16_invalid
.read_utf16_byte:
 mov [rdi],al
 inc rdi
 jmp .read_utf16_loop
.read_utf16_done:
 mov byte ptr [rdi],0
 mov rax,[rbp-24]
 leave
 ret
.read_utf16_invalid:
 leave
 mov eax,130
 jmp guard_raise
