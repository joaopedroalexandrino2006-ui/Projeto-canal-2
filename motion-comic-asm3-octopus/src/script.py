import json,re
S=[l.split(' ',2) for l in '''a1 cut O HOMEM-ARANHA/LEVOU UM TAPA|NA CARA
a2 smash E QUASE DESISTIU|DE SER HERÓI!
b1 whipL E A CULPA|FOI DELE!
b2 smash ACHOU OS BANDIDOS|TÃO FÁCEIS,
b3 whipR QUE PEDIU UM|VILÃO DE VERDADE.
c1 fade PEDIU, CHEGOU.
c2 smash DOUTOR|OCTOPUS!
c3 whipL UM GÊNIO|NUCLEAR
c4 whipR COM QUATRO|BRAÇOS DE METAL.
d1 zoom ATÉ QUE O|LABORATÓRIO
d2 smash EXPLODE!
d3 fade ELE SOBREVIVE,
d4 whipU MAS OS BRAÇOS|GRUDARAM NO CORPO
d5 zoom E A MENTE|QUEBROU.
d6 whipR AGORA O HOSPITAL|INTEIRO É REFÉM.
e1 smash O ARANHA ENTRA|PELA JANELA,
e2 whipL CHEIO DE|PIADINHA,
e3 whipR E É AGARRADO PELOS|QUATRO BRAÇOS,
e4 smash LEVA UM TAPA
e5 whipL E É JOGADO|PRA FORA.
e6 whipD QUE|HUMILHAÇÃO!
f1 fade PRIMEIRA DERROTA|DA VIDA.
f2 whipL PETER QUER|LARGAR TUDO.
g1 cloud ENQUANTO ISSO,
g2 smash OCTOPUS TOMA UMA|USINA NUCLEAR!
h1 whipL AÍ, O TOCHA|HUMANA/DÁ UMA PALESTRA|NA ESCOLA
h2 zoom E DIZ:/NUNCA|DESISTAM!
h3 smash ERA O QUE PETER|PRECISAVA OUVIR!
i1 whipD ELE INVADE|A USINA,
i2 whipR PREPARA UMA|FÓRMULA QUÍMICA
i3 smash E DERRETE|DOIS BRAÇOS,
i4 zoom UM NO OUTRO!
j1 whipL MAS AINDA|FALTAM DOIS!
j2 whipU ELE JOGA TEIA|NA CARA DO VILÃO,
j3 zoom ESPERA A|HORA CERTA, E...
j4 smash POW!/UM SOCO|NO QUEIXO!
k1 fade O GÊNIO|DO MAL,
k2 whipD NOCAUTEADO|NO SOCO!
l1 whipR DEPOIS, O ARANHA VAI/AGRADECER|AO TOCHA,
l2 whipL QUE NÃO ENTENDEU|FOI NADA!
m1 zoom OCTOPUS É O|MAIOR VILÃO|DO ARANHA?
n1 smash COMENTA AÍ/E SE INSCREVE NO|COMICS CONTADOR.
n2 whipR E CUIDADO COM|O QUE VOCÊ PEDE!
n3 fade VAI QUE CHEGA/COM QUATRO|BRAÇOS!'''.split('\n')]
A=json.load(open('asr.json'))
FIX={}
A=[[FIX.get(w,w),t] for w,t in A if w not in()]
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
END=73.5
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
