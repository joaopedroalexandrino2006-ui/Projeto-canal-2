# caixas dos quadros usados
import subprocess,re
T={}
s=open('src/xy.py').read();s=re.sub(r'range\(\d+,\d+\)','range(165,186)',s)
for l in subprocess.run(['python3','-c',s],capture_output=True,text=True).stdout.splitlines():
    n,*q=l.split();T[int(n)]=[tuple(map(int,x.split(','))) for x in q]
want='166abcdef 167c 169eh 170bh 171dh 172cdfg 173cdefi 174abcefgh 175abdeh 177bdfh 178de 179abc 180b 181e 182abcdf 183aefg 184afhi 185i'.split()
L=["KS=3","P={"]
for w in want:
    n=int(w[:3])
    for l in w[3:]:
        i='abcdefghi'.index(l)
        if i>=len(T[n]):print('falta',w,l,T[n]);continue
        c,a,e,b=T[n][i]
        if n==175 and l=='e':a=756
        if (n,l)==(169,'h'):b=1550
        if (n,l)==(170,'b'):b=590-112+12
        if (n,l)==(166,'d'):b=960
        L.append(f"'{n}{l}': ({n}, {c+3}, {a+3}, {e-3}, {b-3}),")
L.append("'165l': (165, 352, 384, 1040, 968)}");L.append("def box(k):return P[k]")
open('src/panels.py','w').write('\n'.join(L))
