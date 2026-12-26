import sys,os
exe,adr=sys.argv[1],sys.argv[2:]; w='C:/Users/tanki/Desktop/Contra-Engine-Dev/Werkzeuge/spielstand/beitritt/zufall-vergleich.py'
q=open(w,encoding='utf-8').read().split('\n'); sys.argv=[w,'.',exe]; __file__=w
exec('\n'.join(q[1:q.index([z for z in q if z.startswith('a, b = (open')][0])]))
for s in adr: print(name(int(s,16)),zeile(int(s,16)))
