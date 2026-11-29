# Windows desktop adapters for the self backend. RAX, RCX and RDX carry
# TRIPOL arguments. Each system call uses Microsoft x64 shadow space.

.section .text.ui_dialog_windows,"ax"
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,32
 mov r8,rax
 mov r9d,edx
 mov rdx,rcx
 xor ecx,ecx
 call qword ptr [rip+iat19]
 test eax,eax
 jz ui_error
 leave
 ret

.section .text.ui_dialog_linux,"ax"
 jmp ui_error

.section .text.ui_error,"ax"
 lea rsi,[rip+1f]
 mov edx,2f-1f
 call writeerr
 mov eax,17
 jmp exit
1: .ascii "TRIPOL runtime error: native dialogs require Windows or UI operation failed\n"
2:

# Standard DLGTEMPLATE with DWORD-aligned controls. ui_form_proc supplies
# the title and labels from the parameters at WM_INITDIALOG.
.section .text.ui_form_template,"ax"
 .long 0x80c80080,0
 .short 4,0,0,240,86,0,0,0
 .balign 4
 .long 0x50000000,0
 .short 8,8,224,16,100,0xffff,0x82,0,0
 .balign 4
 .long 0x50810080,0
 .short 8,26,224,16,101,0xffff,0x81,0,0
 .balign 4
 .long 0x50010001,0
 .short 100,57,64,18,1,0xffff,0x80,79,75,0,0
 .balign 4
 .long 0x50010000,0
 .short 168,57,64,18,2,0xffff,0x80,67,97,110,99,101,108,0,0

.section .text.mouse_axis_windows,"ax"
 # Only read the focused window. Scale in-range coordinates to logical pixels.
 push rbp
 mov rbp,rsp
 and rsp,-16
 sub rsp,80
 mov [rsp+56],rax
 mov [rsp+64],rcx
 call qword ptr [rip+iat60]
 test rax,rax
 jz 3f
 cmp rax,[rip+game_state]
 jne 3f
 lea rcx,[rsp+32]
 call qword ptr [rip+iat112] # GetCursorPos
 test eax,eax
 jz 3f
 mov rcx,[rip+game_state]
 lea rdx,[rsp+32]
 call qword ptr [rip+iat113] # ScreenToClient
 test eax,eax
 jz 3f
 mov rcx,[rip+game_state]
 lea rdx,[rsp+40]
 call qword ptr [rip+iat58]
 test eax,eax
 jz 3f
 mov eax,[rsp+32]
 cmp eax,[rsp+48]
 jae 3f
 mov eax,[rsp+36]
 cmp eax,[rsp+52]
 jae 3f
 cmp qword ptr [rsp+56],0
 jne 1f
 mov eax,[rsp+32]
 mov ecx,[rsp+48]
 jmp 2f
1: mov ecx,[rsp+52]
2: imul rax,[rsp+64]
 xor edx,edx
 div rcx
 leave
 ret
3: mov rax,-1
 leave
 ret
