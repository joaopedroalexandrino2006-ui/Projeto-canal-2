import json
S=[l.split(' ',2) for l in '''h1 none ESSE HOMEM
h2 smash TÁ CAINDO|DO ESPAÇO.
h3 flash O HOMEM-ARANHA/PULA DE
h3b whipR UM JATO EM|MOVIMENTO
h4 zoom PRA SALVAR|A VIDA DELE!
h5 smash E SABE O QUE|ELE GANHA/EM TROCA?
h6 smash UM CARTAZ|DE PROCURADO.
t1 flash ESSA É A|PRIMEIRA REVISTA/DO HOMEM-ARANHA,
t2 cut DE 1963.
s1 fade O TIO BEN|MORREU.
s2 fade O PETER|E A TIA MAY/FICARAM SOZINHOS,
s3 whipL SEM DINHEIRO/NEM PRO ALUGUEL.
s4 zoom ELE ATÉ PENSA|EM ROUBAR.
s5 whipL COM AQUELES|PODERES,/NINGUÉM IA CONSEGUIR|PARAR ELE.
s6 smash MAS ELE NÃO É|LADRÃO.
w1 flash ENTÃO ELE VOLTA|A FAZER SHOW,
w2 whipR LOTA A PLATEIA,
w3 whipL E NA HORA|DE RECEBER,
w4 smash VEM UM CHEQUE/EM NOME DO|HOMEM-ARANHA.
w5 whipD ELE VAI NO BANCO/E O CARA PEDE|A IDENTIDADE.
w6 smash POIS É,/ELE NÃO CONSEGUE|SACAR.
j1 smash E PIORA,/O DONO DO JORNAL,
j2 smash J. JONAH|JAMESON,
j3 whipL DECIDE QUE O|HOMEM-ARANHA/É UMA AMEAÇA.
j4 whipR O SHOW É|CANCELADO/PRA SEMPRE!
p1 fade O PETER PROCURA|EMPREGO
p2 whipL E NINGUÉM|QUER ELE.
p3 whipR AÍ ELE VÊ|A TIA MAY/ESCONDIDA,
p4 zoom EMPENHANDO|AS PRÓPRIAS JOIAS.
r1 whipL SÓ QUE O JAMESON|TEM UM FILHO,
r2 zoom O JOHN,/UM ASTRONAUTA.
r3 whipU O FOGUETE SOBE!
r4 zoom E UMA PEÇA|SE SOLTA/NO ESPAÇO.
r5 smash A CÁPSULA|TÁ CAINDO,/SEM CONTROLE.
r6 whipR OS MILITARES|TENTAM PEGAR
r7 whipL COM UMA REDE,/NÃO FUNCIONA.
r8 fade NINGUÉM SABE|O QUE FAZER.
v1 smash AÍ ELE ENTRA|PELA JANELA.
v2 whipL O ARANHA PEGA|A PEÇA RESERVA,
v3 whipR INVADE UMA|BASE MILITAR
v4 whipU E CONVENCE|UM PILOTO/A DECOLAR|COM ELE.
v5 zoom ELE SÓ TEM|UMA CHANCE:
v6 smash SE ERRAR,/MORRE.
v7 smash ELE ATIRA|A TEIA
v8 flash E ACERTA!
v9 whipR ELE SE ARRASTA/CONTRA O VENTO,
v10 zoom CHEGA NA|CÁPSULA
v11 flash E ENCAIXA|A PEÇA.
z1 whipU O PARAQUEDAS|ABRE.
z2 zoom O FILHO|DO JAMESON/TÁ VIVO.
z3 flash AGORA TODO MUNDO/VAI AMAR O|HOMEM-ARANHA,
z4 smash NÉ?
z5 fade NO DIA SEGUINTE,/ELE ABRE|O JORNAL.
z6 smash ESTE JORNAL EXIGE/QUE O HOMEM-ARANHA/SEJA PRESO!
z7 smash O JAMESON DIZ QUE/FOI TUDO ARMAÇÃO,
z8 whipL QUE FOI O|PRÓPRIO ARANHA/QUE SABOTOU|A CÁPSULA.
z9 whipR E O POVO|ACREDITA.
y1 flash ELE SALVOU|O FILHO DO CARA
y2 smash E VIROU O HOMEM|MAIS PROCURADO/DO PAÍS.
y3 fade E EM CASA,/ATÉ A TIA MAY TORCE/PRA POLÍCIA PRENDER|O HOMEM-ARANHA,
y4 cut SEM SABER QUE/ELE TÁ SENTADO|DO LADO DELA.
c1 zoom E VOCÊ,/CONTINUARIA|SALVANDO/QUEM TE ODEIA?
c2 cut COMENTA AÍ
c3 whipU E SEGUE O|COMICS CONTADOR/PRA NÃO PERDER/A PRÓXIMA HISTÓRIA!'''.split('\n')]
GAPS=json.load(open('gaps.json'))
rm=lambda t:t+sum(g for a,g in GAPS if t>=a)
A=json.load(open('asr.json'));q=[w for w,_ in A];j=q.index('para');A.pop(j+1);j=next(i for i,x in enumerate(A) if x[1]==49.16);A.insert(j+1,['que',49.33]);i=0;out=[];log=[]
for id,tr,txt in S:
    caps=[]
    for ph in txt.split('/'):
        L=[]
        for ln in ph.split('|'):
            r=[]
            for w in ln.split():r.append([w,rm(A[i][1]+.07)]);log.append((w,A[i][0]));i+=1
            L.append(r)
        caps.append(L)
    out.append(dict(id=id,tr=tr,s=0 if not out else caps[0][0][0][1]-.07,caps=caps))
assert i==len(A),(i,len(A))
END=rm(112.27)+1.2
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=GAPS),open('timeline.json','w'),ensure_ascii=False)
print(round(END,2));print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out))
import re
nz=lambda s:re.sub('[^A-ZÀ-Ý0-9-]','',s.upper())
print([l for l in log if nz(l[0])!=nz(l[1])])
