import json,re
S=[l.split(' ',2) for l in '''a1 cut O DOUTOR DESTINO
a2 smash SEQUESTROU O|HOMEM-ARANHA!
a3 whipL SÓ QUE PEGOU|O CARA ERRADO!
a4 zoom E QUEM TAVA|NA FANTASIA?
a5 smash O VALENTÃO
a6 whipR QUE FAZ BULLYING|COM ELE!
b1 fade O DESTINO QUER|ACABAR COM O
b2 smash QUARTETO|FANTÁSTICO.
b3 whipL ENTÃO USA|UMA ARANHA
b4 zoom PRA MANDAR|UMA MENSAGEM...
b5 smash DIRETO PRO|SENTIDO ARANHA!
c1 zoom JUNTE-SE A MIM,
c2 whipU E DOMINAREMOS|O MUNDO!
c3 smash NÃO, VALEU,|CABEÇA DE LATA!
c4 whipL O ARANHA ENCHE
c5 smash ELE DE TEIA...
c6 whipR MAS ERA|UM ROBÔ!
d1 whipD O CHÃO SE ABRE,
d2 smash O DESTINO ATIRA,
d3 smash E O ARANHA FOGE
d4 whipD PELO RIO!
e1 fade ENQUANTO ISSO,|O FLASH THOMPSON
e2 whipL SE VESTE DE|HOMEM-ARANHA
e3 whipR PRA ASSUSTAR|O PETER PARKER.
e4 zoom O DESTINO TEM UM|DETECTOR DE ARANHA!/ELE APITA
e5 whipL POR CAUSA|DO PETER...
e6 smash MAS O DESTINO|CAPTURA O FLASH!
f1 smash QUARTETO FANTÁSTICO,|RENDAM-SE!
f2 whipL OU O ARANHA MORRE|EM UMA HORA!
f3 zoom O PETER PENSA:
f4 cut É SÓ FICAR|EM CASA,/E NUNCA MAIS|VER O FLASH!
f5 smash MAS HERÓI|É HERÓI.
g1 fade ELE APAGA|A LUZ DA CASA
g2 whipL PRA ENGANAR|A TIA MAY,
g3 whipU E PARTE|PRA BRIGA!
h1 smash RAIO NO DEDO!
h2 smash BOLAS DE AÇO!
h3 smash CHÃO PEGANDO|FOGO!
h4 smash CHOQUE ELÉTRICO!
i1 whipL AÍ O ARANHA JOGA|A TEIA NO DESTINO...
i2 smash E A ARMADURA|DE METAL/LEVA UM CHOQUE|MUITO PIOR!
j1 whipR MAS O DESTINO
j2 smash CEGA O ARANHA!
j3 whipL ELE ESCORREGA,
j4 smash E É O FIM!
j5 whipU ATÉ O QUARTETO|CHEGAR!
j6 zoom O DESTINO VÊ,
j7 whipL E FOGE!
k1 fade E O FLASH?
k2 smash VIROU HERÓI|DA ESCOLA!
k3 whipL FALOU QUE BOTOU|O DESTINO PRA CORRER!
k4 zoom E O PETER?/SORTE PÉSSIMA,|COMO SEMPRE.
l1 whipR VOCÊ SALVARIA|QUEM FAZ BULLYING|COM VOCÊ?
l2 smash COMENTA AÍ!/E SEGUE O|COMICS CONTADOR.
l3 whipL E CUIDADO COM|A FANTASIA...
l4 smash O DESTINO AINDA|TÁ PROCURANDO!'''.split('\n')]
A=json.load(open('asr.json'));A.insert(116,['o',42.0])
FIX={}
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
END=88.6
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
