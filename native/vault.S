# The exclusive lock is held by this CLI process. The kernel releases the
# descriptor on normal exit, an error or interruption. The lock file remains.
.section .text.vault_lock_linux,"ax"
 mov rdi,rax
 mov esi,0xa0042              # O_CLOEXEC | O_NOFOLLOW | O_CREAT | O_RDWR
 mov edx,384                  # 0600
 mov eax,2
 syscall
 test rax,rax
 js .vl_fail
 mov edi,eax
 sub rsp,144
 mov rsi,rsp
 mov eax,5                    # fstat
 syscall
 test eax,eax
 jnz .vl_close
 mov eax,[rsp+24]
 and eax,0xf000
 cmp eax,0x8000
 jne .vl_close
 mov esi,6                    # LOCK_EX | LOCK_NB
 mov eax,73                   # flock
 syscall
 test eax,eax
 jnz .vl_close
 add rsp,144
 mov eax,1
 ret
.vl_close:
 mov eax,3
 syscall
 add rsp,144
.vl_fail:
 xor eax,eax
 ret

.section .text.vault_lock_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,64
 mov rcx,rax
 mov edx,0xc0000000           # GENERIC_READ | GENERIC_WRITE
 xor r8d,r8d                  # No sharing while this process holds the lock.
 xor r9d,r9d
 mov qword ptr [rsp+32],4      # OPEN_ALWAYS
 mov qword ptr [rsp+40],0x200080 # FILE_FLAG_OPEN_REPARSE_POINT | normal
 mov qword ptr [rsp+48],0
 call qword ptr [rip+iat6]
 cmp rax,-1
 setne al
 movzx eax,al
 leave
 ret

# RAX=temp, RCX=destination, RDX=replace, R8=destination directory.
# 0 means unchanged, 1 means committed and 2 means committed but the final
# directory flush failed. Temporary and final paths are on the same filesystem.
.section .text.vault_publish_linux,"ax"
 push rbp
 mov rbp,rsp
 sub rsp,48
 mov [rbp-8],rax
 mov [rbp-16],rcx
 mov [rbp-24],rdx
 mov [rbp-32],r8
 mov rdi,rax
 mov esi,0xa0001              # O_CLOEXEC | O_NOFOLLOW | O_WRONLY
 mov eax,2
 syscall
 test rax,rax
 js .vp_fail
 mov edi,eax
 mov eax,74                   # fsync
 syscall
 mov r9d,eax
 mov eax,3                    # close
 syscall
 or eax,r9d
 jnz .vp_fail
 cmp qword ptr [rbp-24],0
 je .vp_new
 mov rdi,[rbp-8]
 mov rsi,[rbp-16]
 mov eax,82                   # rename
 syscall
 jmp .vp_renamed
.vp_new:
 mov edi,-100
 mov rsi,[rbp-8]
 mov edx,-100
 mov r10,[rbp-16]
 mov r8d,1                    # RENAME_NOREPLACE
 mov eax,316                  # renameat2
 syscall
.vp_renamed:
 test eax,eax
 jnz .vp_fail
 mov rax,[rbp-32]
 call vault_sync_dir
 test eax,eax
 jz .vp_unsynced
 leave
 ret
.vp_unsynced:
 mov eax,2
 leave
 ret
.vp_fail:
 xor eax,eax
 leave
 ret

.section .text.vault_sync_dir_linux,"ax"
 mov rdi,rax
 mov esi,0x90000              # O_CLOEXEC | O_DIRECTORY
 mov eax,2
 syscall
 test rax,rax
 js .vs_failed
 mov edi,eax
 mov eax,74
 syscall
 mov r9d,eax
 mov eax,3
 syscall
 or eax,r9d
 sete al
 movzx eax,al
 ret
.vs_failed:
 xor eax,eax
 ret

.section .text.vault_publish_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,96
 mov [rsp+56],rax
 mov [rsp+64],rcx
 mov [rsp+72],rdx
 mov rcx,rax
 mov edx,0x40000000           # GENERIC_WRITE for FlushFileBuffers
 xor r8d,r8d
 xor r9d,r9d
 mov qword ptr [rsp+32],3     # OPEN_EXISTING
 mov qword ptr [rsp+40],0x200080
 mov qword ptr [rsp+48],0
 call qword ptr [rip+iat6]
 cmp rax,-1
 je .vpw_fail
 mov [rsp+80],rax
 mov rcx,rax
 call qword ptr [rip+iat118]  # FlushFileBuffers
 mov [rsp+88],eax
 mov rcx,[rsp+80]
 call qword ptr [rip+iat7]
 test eax,eax
 jz .vpw_fail
 cmp dword ptr [rsp+88],0
 je .vpw_fail
 mov rcx,[rsp+56]
 mov rdx,[rsp+64]
 mov r8d,[rsp+72]
 or r8d,8                    # MOVEFILE_WRITE_THROUGH, plus optional replace
 call qword ptr [rip+iat119]  # MoveFileExA
 test eax,eax
 setne al
 movzx eax,al
 leave
 ret
.vpw_fail:
 xor eax,eax
 leave
 ret

# Rename an already verified directory without replacing any existing version.
# RAX=stage, RCX=destination, RDX=parent.
.section .text.publish_update_directory_linux,"ax"
 push rdx
 mov rsi,rax
 mov r10,rcx
 mov edi,-100
 mov edx,-100
 mov r8d,1                    # RENAME_NOREPLACE
 mov eax,316
 syscall
 pop rdx
 test rax,rax
 jnz .update_rename_failed
 mov rax,rdx
 call vault_sync_dir
 test eax,eax
 jnz .update_rename_done
 mov eax,2
.update_rename_done:
 ret
.update_rename_failed:
 xor eax,eax
 ret

.section .text.publish_update_directory_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,32
 mov rdx,rcx
 mov rcx,rax
 mov r8d,8                   # MOVEFILE_WRITE_THROUGH
 call qword ptr [rip+iat119]
 test eax,eax
 setne al
 movzx eax,al
 leave
 ret

# Read an exactly sized signed asset into a packed arena buffer.
# RAX=filename, RCX=expected bytes. Returns zero on a size mismatch.
.section .text.update_read_asset,"ax"
 test rcx,rcx
 jz bounds
 cmp rcx,16777216
 ja bounds
 push rbp
 mov rbp,rsp
 sub rsp,48
 mov [rbp-8],rax
 mov [rbp-16],rcx
 mov rax,rcx
 call alloc
 mov [rbp-24],rax
 mov rax,[rbp-8]
 xor edx,edx
 call file_open
 mov [rbp-32],rax
 mov qword ptr [rbp-40],0
.update_read_chunk:
 mov rdx,[rbp-16]
 sub rdx,[rbp-40]
 jz .update_read_end
 mov rax,[rbp-32]
 mov rsi,[rbp-24]
 add rsi,[rbp-40]
 call file_chunk_read
 test rax,rax
 jle .update_read_mismatch
 add [rbp-40],rax
 jmp .update_read_chunk
.update_read_end:
 mov rax,[rbp-32]
 lea rsi,[rbp-48]
 mov edx,1
 call file_chunk_read
 test rax,rax
 jz .update_read_close
.update_read_mismatch:
 mov qword ptr [rbp-24],0
.update_read_close:
 mov rax,[rbp-32]
 call file_close
 mov rax,[rbp-24]
 leave
 ret

# Store the same bytes that the updater hashed. Create exclusively.
# RAX=filename, RCX=packed buffer, RDX=length, R8=executable.
.section .text.update_write_asset,"ax"
 test rdx,rdx
 jz bounds
 cmp rdx,16777216
 ja bounds
 test rcx,rcx
 jz bounds
 push rbp
 mov rbp,rsp
 sub rsp,32
 mov [rbp-8],rcx
 mov [rbp-16],rdx
 mov qword ptr [rbp-24],0
 lea edx,[r8+3]
 call file_open
 mov [rbp-32],rax
.update_write_chunk:
 mov rdx,[rbp-16]
 sub rdx,[rbp-24]
 jz .update_write_close
 mov rax,[rbp-32]
 mov rsi,[rbp-8]
 add rsi,[rbp-24]
 call file_chunk_write
 test rax,rax
 jle .update_write_failed
 add [rbp-24],rax
 jmp .update_write_chunk
.update_write_failed:
 mov rax,[rbp-32]
 call file_close
 xor eax,eax
 leave
 ret
.update_write_close:
 mov rax,[rbp-32]
 call file_close
 mov eax,1
 leave
 ret
