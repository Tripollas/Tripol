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
