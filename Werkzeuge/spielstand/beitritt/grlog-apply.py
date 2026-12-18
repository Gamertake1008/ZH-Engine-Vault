# TEST-ONLY, never commit. ZH_TEST_GRLOG=<file>: log AIGroup::remove and AI::destroyGroup with call stacks (module offsets).
import sys
p='GeneralsMD/Code/GameEngine/Source/GameLogic/AI/AIGroup.cpp'
helper='''static void grlogTest(const char *what, unsigned gid, unsigned oid) { if (!getenv("ZH_TEST_GRLOG")) return; FILE *f = fopen(getenv("ZH_TEST_GRLOG"), "a"); if (!f) return; void *st[8]; USHORT n = CaptureStackBackTrace(1, 8, st, nullptr); char *base = (char*)GetModuleHandleA(nullptr); fprintf(f, "%u %s g%u o%u", TheGameLogic->getFrame(), what, gid, oid); for (USHORT i = 0; i < n; ++i) fprintf(f, " %llx", (unsigned long long)((char*)st[i] - base)); fprintf(f, "\\n"); fclose(f); } // GRLOG TEST-ONLY
'''
r=[('''Bool AIGroup::remove( Object *obj )
{
''',helper+'''Bool AIGroup::remove( Object *obj )
{
	grlogTest("remove", m_id, obj ? (unsigned)obj->getID() : 0u); // GRLOG TEST-ONLY
''')]
p2='GeneralsMD/Code/GameEngine/Source/GameLogic/AI/AI.cpp'
r2=[('''void AI::destroyGroup( AIGroup *group )
{
''','''void AI::destroyGroup( AIGroup *group )
{
	if (getenv("ZH_TEST_GRLOG")) { FILE *f = fopen(getenv("ZH_TEST_GRLOG"), "a"); if (f) { fprintf(f, "%u destroy g%u\\n", TheGameLogic->getFrame(), group ? group->getID() : 0u); fclose(f); } } // GRLOG TEST-ONLY
''')]
for path,rr in ((p,r),(p2,r2)):
    b=open(path,'rb').read().decode('latin1'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
    for a,c in rr:
        if '--revert' in sys.argv: assert s.count(c)==1; s=s.replace(c,a)
        else: assert s.count(a)==1,a; s=s.replace(a,c)
    open(path,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1'))
print('ok')
