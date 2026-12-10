"""Test-Patch (nie einchecken): sperrt die double-Ueberladungen von WWMath (= delete), damit der Compiler
jede Aufrufstelle meldet.  python finde-double-test.py <engine-ordner>"""
import re, sys, os
p=os.path.join(sys.argv[1],'Core/Libraries/Source/WWVegas/WWMath/wwmath.h')
raw=open(p,'rb').read().decode('utf-8'); s=raw.replace('\r\n','\n')
names=['Acos','Asin','Atan','Atan2','Cos','Sin','Tan','Cosh','Sinh','Tanh','Exp','Log']
for n in names:
    args='double x, double y' if n=='Atan2' else r'double \w+'
    d=re.compile(r'static WWINLINE double +'+n+r'\(('+args+r')\);')
    m=d.search(s); assert m,n
    s=s[:m.start()]+'static double '+n+'('+m.group(1)+') = delete;'+s[m.end():]
    body=re.compile(r'\nWWINLINE double WWMath::'+n+r'\(double[^)]*\)\n\{.*?\n\}\n', re.S)
    m=body.search(s); assert m,('def',n)
    s=s[:m.start()]+'\n'+s[m.end():]
open(p,'wb').write(s.replace('\n','\r\n').encode('utf-8')); print('ok')
