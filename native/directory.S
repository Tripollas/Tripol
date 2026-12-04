# Return 0 for missing, 1 for a directory, 2 for a regular file, and
# 3 for other nodes. Windows directory reparse points are reported as 4.

.section .text.file_kind_linux,"ax"
 sub rsp,152
 mov rsi,rax
 mov edi,-100              # AT_FDCWD
 mov rdx,rsp
 mov r10d,0x100            # AT_SYMLINK_NOFOLLOW
 mov eax,262             # newfstatat
 syscall
 test eax,eax
 js 3f
 mov eax,[rsp+24]          # st_mode on x86-64 Linux
 and eax,0xf000
 cmp eax,0x4000
 je 1f
 cmp eax,0x8000
 je 2f
 mov eax,3
 jmp 4f
1: mov eax,1
 jmp 4f
2: mov eax,2
 jmp 4f
3: xor eax,eax
4: add rsp,152
 ret

.section .text.file_kind_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,32
 mov rcx,rax
 call qword ptr [rip+iat108]
 cmp eax,-1
 je 3f
 test eax,0x400
 jnz 2f
 test eax,16
 jnz 1f
 test eax,64
 jnz 4f
 mov eax,2
 leave
 ret
1: mov eax,1
 leave
 ret
2: test eax,16
 jz 4f
 mov eax,4
 leave
 ret
3: xor eax,eax
 leave
 ret
4: mov eax,3
 leave
 ret

.section .text.directory_entries_linux,"ax"
 # RAX directory without trailing slash.
 push rbp
 mov rbp,rsp
 sub rsp,4096
 test byte ptr [rsp],0
 sub rsp,64
 mov [rbp-8],rax
 mov eax,16
 call list_new
 mov [rbp-16],rax
 mov rdi,[rbp-8]
 mov esi,0xb0000           # O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC
 xor edx,edx
 mov eax,2
 syscall
 test eax,eax
 js file_error
 mov [rbp-24],rax
.read_dir:
 mov rdi,[rbp-24]
 mov rsi,rsp
 mov edx,4096
 mov eax,217               # getdents64
 syscall
 cmp eax,-4
 je .read_dir
 test eax,eax
 js .directory_failed
 jz .directory_done
 mov [rbp-32],rax
 mov qword ptr [rbp-40],0
.dirent:
 mov rax,[rbp-40]
 cmp rax,[rbp-32]
 jae .read_dir
 lea rcx,[rsp+rax]
 movzx edx,word ptr [rcx+16]
 cmp edx,20
 jb .directory_failed
 add rax,rdx
 cmp rax,[rbp-32]
 ja .directory_failed
 mov [rbp-40],rax
 lea rcx,[rcx+19]
 mov rax,[rbp-16]
 call directory_add
 jmp .dirent
.directory_done:
 mov rdi,[rbp-24]
 mov eax,3
 syscall
 mov rax,[rbp-16]
 leave
 ret
.directory_failed:
 mov rdi,[rbp-24]
 mov eax,3
 syscall
 jmp file_error

.section .text.directory_entries_windows,"ax"
 # RAX path pattern, constructed by the caller without reading entries.
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,384
 mov [rsp+352],rax
 mov eax,16
 call list_new
 mov [rsp+360],rax
 mov rcx,[rsp+352]
 lea rdx,[rsp+32]
 call qword ptr [rip+iat109]
 cmp rax,-1
 je 2f
 mov [rsp+368],rax
1: lea rcx,[rsp+76]        # WIN32_FIND_DATAA.cFileName
 mov rax,[rsp+360]
 call directory_add
 mov rcx,[rsp+368]
 lea rdx,[rsp+32]
 call qword ptr [rip+iat110]
 test eax,eax
 jnz 1b
 call qword ptr [rip+iat5]
 mov [rsp+376],eax
 mov rcx,[rsp+368]
 call qword ptr [rip+iat111]
 cmp dword ptr [rsp+376],18 # ERROR_NO_MORE_FILES
 jne file_error
 jmp 3f
2: call qword ptr [rip+iat5]
 cmp eax,2                 # ERROR_FILE_NOT_FOUND (empty directory)
 jne file_error
3: mov rax,[rsp+360]
 leave
 ret

.section .text.directory_add,"ax"
 # RAX list, RCX name. Skip dot entries and copy the name out of the OS buffer.
 cmp word ptr [rcx],46
 je 1f
 cmp word ptr [rcx],0x2e2e
 jne 2f
 cmp byte ptr [rcx+2],0
 je 1f
2: push rbp
 mov rbp,rsp
 sub rsp,24
 mov [rbp-8],rax
 mov [rbp-16],rcx
 mov rax,rcx
 call strlen
 inc rax
 mov [rbp-24],rax
 call alloc
 mov rdi,rax
 mov rsi,[rbp-16]
 mov rcx,[rbp-24]
 cld
 rep movsb
 mov rcx,rax
 mov rax,[rbp-8]
 call list_add
 leave
1: ret


.section .text.file_size_linux,"ax"
# RAX path. Return size of regular file or -1. No final symlink following.
 sub rsp,152
 mov rsi,rax
 mov edi,-100
 mov rdx,rsp
 mov r10d,0x100
 mov eax,262
 syscall
 test eax,eax
 js .size_linux_fail
 mov eax,[rsp+24]
 and eax,0xf000
 cmp eax,0x8000
 jne .size_linux_fail
 mov rax,[rsp+48]
 add rsp,152
 ret
.size_linux_fail:
 mov rax,-1
 add rsp,152
 ret

.section .text.file_size_windows,"ax"
# RAX path. Caller rejects wildcard paths.
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,384
 mov rcx,rax
 lea rdx,[rsp+32]
 call qword ptr [rip+iat109]
 cmp rax,-1
 je .size_windows_fail
 mov [rsp+368],rax
 mov eax,[rsp+32]
 test eax,0x450
 jnz .size_windows_close_fail
 mov eax,[rsp+60]
 shl rax,32
 mov edx,[rsp+64]
 or rax,rdx
 mov [rsp+360],rax
 mov rcx,[rsp+368]
 call qword ptr [rip+iat111]
 test eax,eax
 jz .size_windows_fail
 mov rax,[rsp+360]
 test rax,rax
 js .size_windows_fail
 leave
 ret
.size_windows_close_fail:
 mov rcx,[rsp+368]
 call qword ptr [rip+iat111]
.size_windows_fail:
 mov rax,-1
 leave
 ret
