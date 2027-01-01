import json,re
S=[l.split(' ',2) for l in '''a1 cut O HOMEM-ARANHA|DÁ UM SOCO
a2 smash E A MÃO SAI|DO OUTRO LADO!
a3 whipL E ESSE VILÃO|SÓ PERDE
a4 whipR PRA UMA COISA/QUE VOCÊ|TEM EM CASA.
a5 smash ESSE É O|HOMEM-AREIA!
b1 fade FLINT MARKO|FUGIU DA PRISÃO
b2 whipL E SE ESCONDEU/NUMA PRAIA DE|TESTES NUCLEARES.
b3 zoom PÉSSIMA|IDEIA!
b4 smash BUM!
b5 fade O CORPO DELE|SE MISTUROU/COM A AREIA!
c1 whipR AGORA ELE VIRA|O QUE QUISER.
c2 zoom O DEDO|VIRA CHAVE
c3 whipL E ELE ENTRA|NO BANCO!
d1 smash O ARANHA|TENTA SEGURAR.
d2 whipD ESCORRE|PELOS DEDOS!
d3 whipR BATE|NO QUEIXO.
d4 smash PARECE FERRO!
d5 whipU E NO MEIO|DA BRIGA,
d6 smash A MÁSCARA|RASGA!
e1 whipL O HERÓI FOGE
e2 whipR PRA COSTURAR!
e3 zoom E COSTURA MAL,|HEIN?
f1 fade NO DIA SEGUINTE,/O AREIA INVADE|UMA ESCOLA,
f2 whipL JUSTO A|DO PETER!
f3 smash E SABE O QUE|ELE EXIGE?
f4 zoom UM DIPLOMA!
f5 whipR O DIRETOR DIZ:
f6 smash NUNCA!/DIPLOMA|SE MERECE!
g1 whipL O ARANHA|ENTRA VOANDO!
g2 smash MAS ACABA|ENGOLIDO
g3 zoom PELA AREIA!
g4 whipD AÍ ELE ROLA|COM O VILÃO/ATÉ O PORÃO,
g5 whipR PEGA UMA|FURADEIRA,
h1 smash O AREIA SE DESFAZ|PRA ESCAPAR.
h2 whipL ERA O QUE|ELE QUERIA!
h3 smash ELE LIGA O/ASPIRADOR|DE PÓ!
h4 zoom O VILÃO|INDESTRUTÍVEL
h5 smash FOI ASPIRADO!
i1 fade E O PRÊMIO|DO PETER?
i2 whipL A ESCOLA TODA/CHAMA ELE|DE COVARDE.
i3 zoom MAS ELE|NÃO DESISTE.
j1 whipR VOCÊ CONTARIA|O SEU SEGREDO?
j2 smash COMENTA AÍ!/E SEGUE O|COMICS CONTADOR.
j3 whipL AGORA, RESPEITA
j4 smash O ASPIRADOR|DA SUA MÃE!'''.split('\n')]
A=json.load(open('asr.json'))
FIX={}
A=[[w,t] for i,(w,t) in enumerate(A) if not(w=='a' and A[i-1][0]=='vira')]
i=0;out=[];log=[]
nz=lambda s:re.sub('[^A-ZÀ-Ý0-9-]','',s.upper())
for id,tr,txt in S:
    caps=[]
    for ph in txt.split('/'):
        L=[]
        for ln in ph.split('|'):
            r=[]
            for w in ln.split():
                r.append([w,A[i][1]+.05]);log.append((w,A[i][0]));i+=1
            L.append(r)
        caps.append(L)
    out.append(dict(id=id,tr=tr,s=0 if not out else caps[0][0][0][1]-.07,caps=caps))
assert i==len(A),(i,len(A))
END=69.0
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
