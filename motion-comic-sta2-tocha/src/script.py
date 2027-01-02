import json,re
S=[l.split(' ',2) for l in '''a1 cut O HOMEM-ARANHA FOI|PEDIR AJUDA
a2 smash E QUASE VIROU|CHURRASCO!
a3 whipL E SABE QUEM|ARMOU PRA ELE?
a4 zoom UMA VELHINHA!
b1 fade UM LADRÃO|CHAMADO RAPOSA
b2 whipL ROUBA UM|DA VINCI DO MUSEU
b3 zoom E DEIXA UM|PEDAÇO DE TEIA/NO LUGAR!
b4 smash PRONTO!/A CIDADE INTEIRA|CULPA O ARANHA.
c1 whipR ELE PENSA:
c2 whipL O TOCHA HUMANA|VAI ME AJUDAR!
c3 zoom SÓ QUE O TOCHA/MORRE DE|INVEJA DELE!
c4 smash EM CHAMAS!
d1 whipR O ARANHA PULA|NA PISCINA
d2 whipD E O TOCHA|FERVE A ÁGUA!
d3 smash ELE JOGA|BOLAS DE TEIA
d4 whipL CHEIAS DE ÁGUA!
d5 zoom O TOCHA CRIA|CLONES DE FOGO!
e1 whipR AÍ O ARANHA|ENCHE ELE
e2 smash DE CIMENTO!
e3 whipD VIROU ESTÁTUA!
f1 fade DEPOIS, INVENTA|UMA TEIA GELADA
f2 smash E APAGA O TOCHA!
g1 whipL MAS, DURANTE|A BRIGA,
g2 whipR ROUBARAM|OUTRO QUADRO.
g3 zoom ENTÃO O ARANHA|É INOCENTE!
g4 whipU O TOCHA ESCREVE|NO CÉU:/VAMOS TRABALHAR|JUNTOS!
h1 fade NO METRÔ, UMA|VELHINHA PEDE:
h2 whipL SEGURA|MINHA BOLSA?
h3 smash ERA COLA!
h4 whipR E A VELHINHA
h5 smash ERA O RAPOSA!
i1 smash O TOCHA DERRETE|A ARMA/BEM NA HORA!
i2 whipL O RAPOSA SE|DISFARÇA DE NOVO
i3 zoom E FOGE|DE PATINS
i4 smash A JATO!
j1 whipR MAS O ARANHA|AGARRA ELE
j2 smash E ARRANCA|A MÁSCARA!
j3 whipL E O DA VINCI?
j4 zoom ESCONDIDO DENTRO|DE UM TELESCÓPIO!
k1 fade QUEM GANHA ESSA?
k2 smash ARANHA OU TOCHA?
k3 smash COMENTA AÍ!/E SEGUE O|COMICS CONTADOR.
k4 whipL E SE UMA VELHINHA|PEDIR PRA SEGURAR/A BOLSA...
k5 smash CORRE!'''.split('\n')]
A=json.load(open('asr.json'))
A=[[w,t] for i,(w,t) in enumerate(A) if not(w=='a' and A[i-1][0]=='Era')]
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
END=68.0
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
