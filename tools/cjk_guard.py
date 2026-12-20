"""Reject stray CJK characters in BioWorld content (Henry: pure EN/VI, never Chinese)."""
import os,re,sys
CJK=re.compile(r'[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\u3040-\u30ff\uac00-\ud7af]')
def check(root):
    bad=[]
    for base in ('data',):
        for r,ds,fs in os.walk(os.path.join(root,base)):
            for f in fs:
                if not f.endswith(('.json','.md','.txt')): continue
                p=os.path.join(r,f)
                try: t=open(p,encoding='utf-8').read()
                except Exception: continue
                m=CJK.findall(t)
                if m: bad.append((os.path.relpath(p,root),''.join(sorted(set(m)))))
    if bad:
        for p,c in bad: print(f'CJK GUARD FAIL {p}: {c}',file=sys.stderr)
        raise SystemExit('CJK guard: stray CJK characters in content data — fix to pure EN/VI')
    return True
