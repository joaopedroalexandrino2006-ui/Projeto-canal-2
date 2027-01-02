import json,re
S=[l.split(' ',2) for l in '''a1 cut O HOMEM-ARANHA|DESPENCA DO CÉU
a2 smash E A TEIA|ERRA O PRÉDIO!
a3 smash ELE CAI|COM TUDO,
a4 whipU E O ABUTRE|VAI EMBORA...
a5 smash @7.48
a6 zoom SORRINDO!
b1 fade O ABUTRE|ESTAVA PRESO,
b2 whipL PRESO MODELO.
b3 zoom SÓ QUE NA OFICINA|DA CADEIA
b4 smash ELE CONSTRUIU OUTRO|APARELHO DE VOO
b5 whipU E SAIU VOANDO
b6 whipL NO BANHO DE SOL.
c1 smash COM ASAS NOVAS,
c2 whipR ELE DRIBLA|HELICÓPTERO
c3 whipL E ASSALTA|A JOALHERIA.
d1 whipR O ARANHA|NEM LIGA,
d2 smash USA O MESMO TRUQUE|DA ÚLTIMA VEZ
d3 whipD E O ABUTRE CAI.
d4 zoom FÁCIL DEMAIS,|NÉ?
e1 smash ERA FINGIMENTO.
e2 whipU ELE SOBE|POR TRÁS
e3 smash E ACERTA UM SOCO|DUPLO NO QUEIXO.
f1 smash O ARANHA CAI,
f2 whipD GIRA NO AR
f3 fade E SOBREVIVE,
f4 zoom COM O BRAÇO|MACHUCADO.
g1 whipL E A DESCULPA|PRA TIA MAY?
g2 zoom JOGANDO VÔLEI.
h1 smash AÍ O ABUTRE|INVADE O JORNAL,
h2 zoom ARMADO,
h3 whipL ATRÁS DO DINHEIRO|DO JAMESON.
i1 fade MESMO COM|UM BRAÇO SÓ,
i2 smash O ARANHA VAI
i3 smash PRA CIMA!
j1 whipR A BRIGA DESTRÓI
j2 smash A REDAÇÃO,
j3 whipD DESCE ATÉ AS|MÁQUINAS GIGANTES,
j4 whipU E O ABUTRE LEVA ELE|PRO ALTO
j5 zoom PRA SOLTAR|LÁ DE CIMA!
k1 fade QUASE LAMENTO|FAZER ISSO.
k2 smash MAS O ARANHA PRENDE/AS ASAS DELE|COM TEIA.
k3 whipD OS DOIS CAEM!
l1 smash ME SALVA,|POR FAVOR!
l2 zoom E O ARANHA FAZ
l3 smash UM PARAQUEDAS|DE TEIA.
m1 whipL O JAMESON|AGRADECE?
m2 smash NADA, QUER COBRAR|O PREJUÍZO
m3 whipR E GANHA TEIA|NA BOCA
m4 smash UMA HORA CALADO.
n1 fade E O PETER TERMINA
n2 zoom ABRAÇADINHO|COM A BETTY.
o1 whipL VOCÊ SALVARIA|O ABUTRE
o2 whipR OU DEIXAVA CAIR?
o3 smash COMENTA AÍ/E SEGUE O|COMICS CONTADOR!'''.split('\n')]
A=[x for x in json.load(open('asr.json')) if x[0]!='-']
FIX={}
i=0;out=[];log=[]
nz=lambda s:re.sub('[^A-ZÀ-Ý0-9-]','',s.upper())
for id,tr,txt in S:
    if txt[0]=='@':out.append(dict(id=id,tr=tr,s=float(txt[1:]),caps=[]));continue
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
END=82.9
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
