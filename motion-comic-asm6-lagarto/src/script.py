import json,re
S=[l.split(' ',2) for l in '''a1 cut ESSE MONSTRO QUER
a2 smash ACABAR COM|A HUMANIDADE!
a3 whipL E UM MENINO|IMPLORA:
a4 whipR NÃO MACHUCA ELE...
a5 zoom É O MEU PAI!
b1 fade NOS PÂNTANOS|DA FLÓRIDA,
b2 smash SURGE O|LAGARTO!
b3 zoom ELE FALA,
b4 smash ARRANCA|ÁRVORES,
b5 whipL E BALA|NEM ARRANHA!
c1 whipR O JORNAL
c2 zoom DESAFIA O|HOMEM-ARANHA.
c3 whipL SÓ QUE O PETER
c4 zoom NÃO TEM DINHEIRO|PRA PASSAGEM!
c5 whipU ENTÃO ELE PENDURA
c6 smash O CHEFE|NO TETO...
c7 whipL E O CHEFE PAGA
c8 whipR A VIAGEM!
d1 fade NO PÂNTANO,
d2 smash UMA GARRA|PUXA O ARANHA
d3 whipD PRA ÁGUA!
d4 zoom ELE AGARRA A|CAUDA DO LAGARTO...
d5 whipL E VOA
d6 whipR QUASE UM|QUILÔMETRO!
e1 smash ELE CAI PERTO|DA CASA DO/DOUTOR CONNORS.
e2 whipL A ESPOSA|TÁ CHORANDO:
e3 zoom O MEU MARIDO
e4 smash É O LAGARTO!
f1 fade ELE PERDEU UM|BRAÇO NA GUERRA,
f2 whipL E CRIOU UM SORO
f3 zoom COM LAGARTOS.
f4 smash O BRAÇO|CRESCEU DE NOVO!
f5 zoom MAS O RESTO|DO CORPO
f6 smash MUDOU JUNTO.
g1 whipL O ARANHA CRIA|UM ANTÍDOTO!
g2 smash MAS O LAGARTO|INVADE A CASA,
g3 smash E DESTRÓI TUDO!
h1 fade VOU CRIAR UM|EXÉRCITO DE RÉPTEIS!
h2 smash O MUNDO|SERÁ MEU!
i1 whipL O ARANHA FAZ|PRANCHAS DE TEIA,
i2 whipR CRUZA|O PÂNTANO,
i3 zoom E ACHA UM FORTE
i4 smash CHEIO DE|CROCODILOS!
j1 whipU ELE SOBE|PELA PAREDE...
j2 whipU E O LAGARTO|SOBE TAMBÉM!
k1 smash ELE PUXA O LAGARTO|PELA CAUDA,
k2 whipD OS DOIS|DESPENCAM,
k3 zoom E O ANTÍDOTO
k4 smash VAI GOELA ABAIXO!
l1 smash NÃO FUNCIONA!
l2 whipD É O FIM|DO ARANHA...
l3 zoom ATÉ AS ESCAMAS|SUMIREM!
m1 fade O DOUTOR PERDE|O BRAÇO DE NOVO.
m2 whipL MAS VOLTA|PRA CASA,
m3 zoom E ABRAÇA|A FAMÍLIA.
n1 whipR E O PETER TIROU|FOTOS DO LAGARTO!
n2 smash O CHEFE|RASGA TUDO!
n3 zoom FALOU QUE|ERA MONTAGEM!
o1 whipL VOCÊ TOMARIA|O SORO
o2 zoom PRA TER O BRAÇO|DE VOLTA?
o3 smash COMENTA AÍ!/E SEGUE O|COMICS CONTADOR.
p1 fade NA PRÓXIMA.../O ABUTRE|TÁ DE VOLTA!'''.split('\n')]
A=json.load(open('asr.json'));_i=next(i for i,x in enumerate(A) if x[0]=='para' and A[i+1][0].strip()=='a');del A[_i+1]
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
END=83.2
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
