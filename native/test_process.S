# Project tests run through a child process with a private working directory
# and bounded, combined stdout/stderr. The host retains the reader and child.
# Private state stores the process and pipe. Offset 24 begins a reusable
# 4097-byte read buffer. The state is never exposed as a TRIPOL pointer.

.section .text.test_process_start_linux,"ax"
 push rbp
 mov rbp,rsp
 sub rsp,48
 mov [rbp-8],rax
 mov [rbp-16],rcx
 mov [rbp-24],rdx
 lea rdi,[rbp-32]
 mov esi,0x80000           # pipe2(O_CLOEXEC)
 mov eax,293
 syscall
 test eax,eax
 js .test_linux_failed
 cmp dword ptr [rbp-32],3
 jb .test_linux_close_both
 cmp dword ptr [rbp-28],3
 jb .test_linux_close_both
 mov edi,[rbp-32]
 mov esi,4                 # F_SETFL
 mov edx,0x800             # O_NONBLOCK on the reader only
 mov eax,72
 syscall
 test eax,eax
 js .test_linux_close_both
 mov eax,57                # fork
 syscall
 test eax,eax
 js .test_linux_close_both
 jz .test_linux_child
 mov rdx,[rbp-24]
 mov qword ptr [rdx],0
 mov [rdx+8],rax
 mov eax,[rbp-32]
 mov [rdx+16],rax
 mov edi,[rbp-28]
 mov eax,3
 syscall
 mov eax,1
 leave
 ret
.test_linux_close_both:
 mov edi,[rbp-32]
 mov eax,3
 syscall
 mov edi,[rbp-28]
 mov eax,3
 syscall
.test_linux_failed:
 xor eax,eax
 leave
 ret
.test_linux_child:
 mov edi,[rbp-28]
 mov esi,1
 mov eax,33                # dup2(write end, STDOUT_FILENO)
 syscall
 test eax,eax
 js .test_linux_child_error
 mov edi,[rbp-28]
 mov esi,2
 mov eax,33
 syscall
 test eax,eax
 js .test_linux_child_error
 lea rdi,[rip+.test_linux_null]
 xor esi,esi
 xor edx,edx
 mov eax,2
 syscall
 test eax,eax
 js .test_linux_child_error
 test eax,eax
 jz 1f
 mov [rbp-36],eax
 mov edi,eax
 xor esi,esi
 mov eax,33
 syscall
 test eax,eax
 js .test_linux_child_error
 mov edi,[rbp-36]
 mov eax,3
 syscall
1: mov rdi,[rbp-16]
 mov eax,80                # chdir
 syscall
 test eax,eax
 js .test_linux_child_error
 mov rdi,[rbp-8]
 mov [rbp-48],rdi
 mov qword ptr [rbp-40],0
 lea rsi,[rbp-48]
 mov rdx,[rip+linux_env]
 mov eax,59                # execve; pipe handles close via FD_CLOEXEC
 syscall
.test_linux_child_error:
 mov edi,126
 mov eax,60
 syscall
 ud2
.test_linux_null: .asciz "/dev/null"

.section .text.test_process_poll_linux,"ax"
 push rbp
 mov rbp,rsp
 sub rsp,16
 mov [rbp-8],rax
1: mov rax,[rbp-8]
 mov rdi,[rax+8]
 lea rsi,[rbp-16]
 mov edx,1                 # WNOHANG
 xor r10d,r10d
 mov eax,61
 syscall
 cmp eax,-4
 je 1b
 test eax,eax
 js 2f
 jz 3f
 mov rcx,[rbp-8]
 mov qword ptr [rcx],1
 mov eax,[rbp-16]
 mov ecx,eax
 and ecx,0x7f
 jz 4f
 lea eax,[rcx+128]
 leave
 ret
2: mov rax,[rbp-8]
 mov qword ptr [rax],1
 mov rax,-3
 leave
 ret
3: mov rax,-2
 leave
 ret
4: shr eax,8
 and eax,255
 leave
 ret

.section .text.test_process_close_linux,"ax"
 push rbp
 mov rbp,rsp
 sub rsp,16
 mov [rbp-8],rax
 cmp qword ptr [rax],0
 jne 2f
 mov rdi,[rax+8]
 mov esi,9
 mov eax,62
 syscall
1: mov rax,[rbp-8]
 mov rdi,[rax+8]
 xor esi,esi
 xor edx,edx
 xor r10d,r10d
 mov eax,61
 syscall
 cmp eax,-4
 je 1b
2: mov rax,[rbp-8]
 mov qword ptr [rax+8],0
 mov rdi,[rax+16]
 mov eax,3
 syscall
 xor eax,eax
 leave
 ret

.section .text.test_process_read_linux,"ax"
 mov r8,rax
 mov rdi,[r8+16]
 lea rsi,[r8+24]
 mov edx,4096
1: xor eax,eax
 syscall
 cmp eax,-4
 je 1b
 jmp test_process_text

.section .text.test_process_start_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,288
 mov [rsp+208],rax
 mov [rsp+216],rcx
 mov [rsp+224],rdx
 xor eax,eax
 lea rdi,[rsp+32]
 mov ecx,22
 rep stosq
 lea rdi,[rsp+232]
 mov ecx,7
 rep stosq
 mov dword ptr [rsp+232],24 # SECURITY_ATTRIBUTES.nLength
 mov dword ptr [rsp+248],1  # SECURITY_ATTRIBUTES.bInheritHandle
 lea rcx,[rsp+256]
 lea rdx,[rsp+264]
 lea r8,[rsp+232]
 xor r9d,r9d
 call qword ptr [rip+iat104]
 test eax,eax
 jz .test_windows_failed
 mov rcx,[rsp+256]
 mov edx,1                 # HANDLE_FLAG_INHERIT
 xor r8d,r8d
 call qword ptr [rip+iat105]
 test eax,eax
 jz .test_windows_cleanup
 lea rcx,[rip+.test_windows_null]
 mov edx,0x80000000        # GENERIC_READ
 mov r8d,3                 # FILE_SHARE_READ | FILE_SHARE_WRITE
 lea r9,[rsp+232]
 mov qword ptr [rsp+32],3  # OPEN_EXISTING
 mov qword ptr [rsp+40],128
 mov qword ptr [rsp+48],0
 call qword ptr [rip+iat6]
 cmp rax,-1
 je .test_windows_cleanup
 mov [rsp+272],rax
 mov dword ptr [rsp+80],104
 mov dword ptr [rsp+140],0x100 # STARTF_USESTDHANDLES
 mov [rsp+160],rax
 mov rax,[rsp+264]
 mov [rsp+168],rax
 mov [rsp+176],rax
 mov rcx,[rsp+208]         # lpApplicationName
 xor edx,edx
 xor r8d,r8d
 xor r9d,r9d
 mov qword ptr [rsp+32],1  # bInheritHandles
 mov qword ptr [rsp+40],0
 mov qword ptr [rsp+48],0
 mov rax,[rsp+216]
 mov [rsp+56],rax          # lpCurrentDirectory
 lea rax,[rsp+80]
 mov [rsp+64],rax
 lea rax,[rsp+184]
 mov [rsp+72],rax
 call qword ptr [rip+iat97]
 test eax,eax
 jz .test_windows_cleanup
 mov rcx,[rsp+192]
 call qword ptr [rip+iat7]
 mov rdx,[rsp+224]
 mov rax,[rsp+184]
 mov [rdx+8],rax
 mov rax,[rsp+256]
 mov [rdx+16],rax
 mov qword ptr [rsp+256],0 # transferred read handle
 mov dword ptr [rsp+280],1
.test_windows_cleanup:
 mov rcx,[rsp+256]
 test rcx,rcx
 jz 1f
 call qword ptr [rip+iat7]
1: mov rcx,[rsp+264]
 test rcx,rcx
 jz 2f
 call qword ptr [rip+iat7]
2: mov rcx,[rsp+272]
 test rcx,rcx
 jz .test_windows_failed
 call qword ptr [rip+iat7]
.test_windows_failed:
 mov eax,[rsp+280]
 leave
 ret
.test_windows_null: .asciz "NUL"

.section .text.test_process_poll_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,48
 mov rcx,[rax+8]
 mov [rsp+32],rcx
 xor edx,edx
 call qword ptr [rip+iat71]
 cmp eax,258               # WAIT_TIMEOUT
 je 1f
 test eax,eax
 jnz 2f
 mov rcx,[rsp+32]
 lea rdx,[rsp+40]
 call qword ptr [rip+iat98]
 test eax,eax
 jz 2f
 mov eax,[rsp+40]
 leave
 ret
1: mov rax,-2
 leave
 ret
2: mov rax,-3
 leave
 ret

.section .text.test_process_close_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,48
 mov [rsp+32],rax
 mov rcx,[rax+8]
 xor edx,edx
 call qword ptr [rip+iat71]
 cmp eax,258
 jne 1f
 mov rax,[rsp+32]
 mov rcx,[rax+8]
 mov edx,124
 call qword ptr [rip+iat106]
 test eax,eax
 jz 1f
 mov rax,[rsp+32]
 mov rcx,[rax+8]
 mov edx,2000
 call qword ptr [rip+iat71]
1: mov rax,[rsp+32]
 mov rcx,[rax+8]
 call qword ptr [rip+iat7]
 mov rax,[rsp+32]
 mov qword ptr [rax+8],0
 mov rcx,[rax+16]
 call qword ptr [rip+iat7]
 xor eax,eax
 leave
 ret

.section .text.test_process_read_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,64
 mov [rsp+56],rax
 mov rcx,[rax+16]
 xor edx,edx
 xor r8d,r8d
 xor r9d,r9d
 lea rax,[rsp+48]
 mov [rsp+32],rax
 mov qword ptr [rsp+40],0
 call qword ptr [rip+iat107]
 test eax,eax
 jz 2f
 mov r8d,[rsp+48]
 test r8d,r8d
 jz 2f
 cmp r8d,4096
 jbe 1f
 mov r8d,4096
1: mov rax,[rsp+56]
 mov rcx,[rax+16]
 lea rdx,[rax+24]
 lea r9,[rsp+48]
 mov qword ptr [rsp+32],0
 call qword ptr [rip+iat3]
 test eax,eax
 jz 2f
 mov eax,[rsp+48]
 jmp 3f
2: xor eax,eax
3: mov r8,[rsp+56]
 lea rsi,[r8+24]
 leave
 jmp test_process_text

.section .text.test_process_text,"ax"
 # Both read adapters leave the buffer in RSI and the count in EAX.
 test eax,eax
 jg 1f
 xor eax,eax
1: mov byte ptr [rsi+rax],0
 xor ecx,ecx
2: cmp ecx,eax
 jae 4f
 cmp byte ptr [rsi+rcx],0
 jne 3f
 mov byte ptr [rsi+rcx],63
3: inc ecx
 jmp 2b
4: mov ecx,eax
 mov rax,rsi
 ret


.section .text.test_process_copy,"ax"
 # Preserve the result as an immutable string before the next read.
 test ecx,ecx
 jz 2f
 push rbp
 mov rbp,rsp
 sub rsp,16
 mov [rbp-8],rax
 inc rcx
 mov [rbp-16],rcx
 mov rax,rcx
 call alloc
 mov rdi,rax
 mov rsi,[rbp-8]
 mov rcx,[rbp-16]
 cld
 rep movsb
 leave
 ret
2: lea rax,[rip+3f]
 ret
3: .byte 0
