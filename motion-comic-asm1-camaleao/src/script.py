import json,re
S=[l.split(' ',2) for l in '''a1 cut TEM DOIS|HOMENS-ARANHA/NESSA HISTÓRIA.
a2 cut UM É HERÓI,
a3 cut O OUTRO É|UM ESPIÃO.
a4 smash E A POLÍCIA/QUER PRENDER|O ERRADO!
b1 cloud TUDO COMEÇA/PORQUE O PETER|TÁ SEM DINHEIRO.
b2 cut E ELE TEM|UMA IDEIA GENIAL:
b3 zoom ENTRAR PRO|QUARTETO FANTÁSTICO!
c1 whipR MARCAR UMA|REUNIÃO?/QUE NADA.
c2 zoom ELE INVADE|O PRÉDIO/PELA JANELA!
c3 cut AÍ CAI UMA CELA|DO TETO!
c4 smash ELE ESCAPA,
c5 whipR ARREMESSA|O COISA,
c6 whipR PRENDE A MÃO/DO SENHOR|FANTÁSTICO/NA TEIA
c7 whipL E FOGE DO FOGO|DO TOCHA!
d1 smash TUDO ISSO|PRA QUÊ?
d2 cut ENTÃO,/VOCÊS PAGAM|QUANTO?
d3 smash NADA!
d4 cut O QUARTETO/NÃO PAGA|SALÁRIO!
d5 whipR E O ARANHA|VAI EMBORA/FURIOSO.
e1 whipU SÓ QUE ALGUÉM|VIU ESSA NOTÍCIA:
e2 cut O CAMALEÃO.
e3 smash UM ESPIÃO|QUE VIRA/QUALQUER PESSOA!
f1 whipL ELE JÁ ROUBOU|PARTE DOS PLANOS/DE UM MÍSSIL.
f2 zoom E PRA ROUBAR|O RESTO,/PRECISA DE|UM CULPADO.
g1 whipR ENTÃO MANDA|UMA MENSAGEM
g2 whipU QUE SÓ|O ARANHA
g3 zoom CONSEGUE|CAPTAR.
g4 whipU ME ENCONTRE NO|TOPO DO PRÉDIO/ÀS DEZ.
g5 cloud VOCÊ VAI SAIR|LUCRANDO.
h1 cut FALOU EM|DINHEIRO,/ELE FOI!
i1 whipL MAS O CAMALEÃO|CHEGA ANTES,/VESTIDO DE|HOMEM-ARANHA,
i2 smash ROUBA|OS PLANOS,
i3 whipL SOLTA UMA|TEIA FALSA
i4 whipR E FOGE DE|HELICÓPTERO.
k1 cloud QUANDO O|VERDADEIRO/POUSA|NO TELHADO,
k2 cut DÁ DE CARA|COM A POLÍCIA!
l1 whipR ELE ESTICA|A TEIA,/VIRA UM|ESTILINGUE HUMANO
l2 smash E SE LANÇA|PELA CIDADE.
l3 cloud DESCE DE|PARAQUEDAS DE TEIA,
l4 whipU FECHA A|ESCOTILHA/DO SUBMARINO|INIMIGO,
l5 whipD SOBE NO|HELICÓPTERO
l6 zoom E ARRANCA|A PORTA/COM AS MÃOS!
m1 cloud PRONTO./ESPIÃO ENTREGUE.
m2 cut ACABOU, NÉ?
m3 smash NÃO!/O CAMALEÃO|SOLTA FUMAÇA,/SOME
m4 cloud E VOLTA|DISFARÇADO/DE POLICIAL.
n1 whipL AS LUZES|SE APAGAM.
n2 cut O ARANHA|ATIRA A TEIA
n3 zoom E ACABOU|O FLUIDO.
o1 cut MESMO ASSIM,/ELE AGARRA|O CARA.
o2 cut E AÍ|O CAMALEÃO/GRITA:
o3 cut SOCORRO!/O CAMALEÃO|SE DISFARÇOU/DE HOMEM-ARANHA!
o4 whipL E A POLÍCIA|AGARRA/O VERDADEIRO!
p1 whipU ELE SE SOLTA|E DESISTE./ELES QUE|SE VIREM,
p2 whipD SÓ QUE A FARDA|DO ESPIÃO/RASGOU|NA BRIGA.
p3 cut E POR BAIXO|DELA,/A FANTASIA DE|HOMEM-ARANHA,
p4 cut PRESO PELO|PRÓPRIO DISFARCE.
q1 fade MAS O PETER|NEM VIU.
q2 zoom FUGIU SOZINHO|PELA NOITE,/DESEJANDO NUNCA/TER TIDO PODERES.
r1 fade E O QUARTETO/FICOU COM|UMA DÚVIDA:
r2 cut E SE UM DIA|ESSE GAROTO/VIRAR PRO|LADO DO CRIME?
s1 whipL AH,/E UM DETALHE:/NESSA HISTÓRIA,/O PRÓPRIO|STAN LEE
s2 whipR ERROU O|NOME DELE./CHAMOU DE|PETER PALMER.
t1 zoom SE INSCREVE NO|COMICS CONTADOR,
t2 cloud PORQUE A PRÓXIMA|HISTÓRIA/JÁ TÁ VINDO!'''.split('\n')]
A=json.load(open('asr.json'))
j=next(i for i,(w,_) in enumerate(A) if w=='Homens');A[j][0]='Homens-Aranha';A.pop(j+1)
FIX={'10.':'dez.','estiling':'estilingue','tira':'atira'}
A=[[FIX.get(w,w),t] for w,t in A];i=0;out=[];log=[]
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
END=119.6
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
