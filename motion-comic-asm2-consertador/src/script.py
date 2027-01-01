import json,re
S=[l.split(' ',2) for l in '''a1 cut VOCÊ CONSERTARIA/SEU RÁDIO POR|UM DÓLAR?
a2 whipU CUIDADO,/PORQUE QUEM|MEXE NELE
a3 smash É UM|ALIENÍGENA!
b1 whipL PETER PARKER|ARRUMA TRABALHO/COM UM|CIENTISTA FAMOSO.
b2 whipR A PRIMEIRA|MISSÃO?/BUSCAR|UM RÁDIO.
b3 whipL QUE EMOÇÃO!
c1 cloud NA OFICINA,
c2 zoom UM VELHINHO|ESQUISITO,/O CONSERTADOR.
c3 smash DE REPENTE,/O SENTIDO|DE ARANHA/DISPARA!
c4 whipR E O CONSERTO|CUSTA SÓ/UM DÓLAR?
d1 cloud NO LABORATÓRIO,
d2 smash DISPARA|DE NOVO!
d3 whipL COM O RÁDIO|DESLIGADO!
d4 zoom PETER ABRE|O APARELHO/E ACHA|A TECNOLOGIA/QUE NINGUÉM|CONHECE.
e1 smash HORA DO|HOMEM-ARANHA!
e2 whipD ELE INVADE|A OFICINA,
e3 whipD DESCE ATÉ|O PORÃO
e4 whipR E DÁ DE CARA|COM ETS!
f1 whipL ELES ESPIONAM|OS MILITARES/PELOS RÁDIOS,
f2 zoom PARA INVADIR|A TERRA!
f3 smash ATRÁS|DE VOCÊ!
g1 smash ELE DESVIA|DO RAIO,
g2 whipU CORRE|PELA PAREDE
g3 whipR E BRIGA COM|TODOS DE UMA VEZ!
g4 zoom TRÊS|CONTRA UM?
g5 whipL COITADOS|DOS TRÊS!
h1 whipR ATÉ O|CONSERTADOR|ATIRAR./ZAP!
h2 fade O ARANHA ACORDA|PRESO NUMA CÚPULA
h3 whipL E ELES COMEÇAM|A TIRAR O AR!
i1 zoom SÓ TEM|UMA SAÍDA:/UM BURAQUINHO.
i2 zoom ELE MIRA|A TEIA
i3 whipR NO PAINEL|LÁ FORA.
i4 smash NA MOSCA!
j1 whipU A CÚPULA|ABRE!
j2 whipR UM ET ERRA|O TIRO,/ACERTA|O PAINEL
j3 smash E TUDO|PEGA FOGO!
k1 whipL OS ETS FOGEM/E LARGAM|O CONSERTADOR/PRA TRÁS.
k2 whipU HAHA!/BELOS AMIGOS!
l1 whipD O ARANHA TENTA|SALVAR O VELHO,
l2 zoom MAS A FUMAÇA|COBRE TUDO.
l3 cloud E NA MÃO DELE/SÓ SOBRA/UMA MÁSCARA!
m1 zoom ENTÃO, QUEM ERA|O CONSERTADOR?
m2 whipL NINGUÉM SABE.
n1 zoom COMENTA|SUA TEORIA/E SE INSCREVE NO|COMICS CONTADOR.
n2 whipR E OLHA,/SE O CONSERTO SAIR|BARATO DEMAIS,/DESCONFIA!'''.split('\n')]
A=json.load(open('asr.json'))
FIX={'Mei.':'May.'}
A=[[FIX.get(w,w),t] for w,t in A if w not in()]
for j,(w,t) in enumerate(A):
    if w=='atirar' and A[j+1][0]=='o':A[j][0]='tirar';i=0;out=[];log=[]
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
END=76.5
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
