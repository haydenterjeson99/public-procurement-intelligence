import sys
s=open(sys.argv[1]).read()
open(sys.argv[2],'w').write(''.join(c if c in '\f\n ' else (chr(ord(c)+29) if 3<=ord(c)<=97 else c) for c in s))
