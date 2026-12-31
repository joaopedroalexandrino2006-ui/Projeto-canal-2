import json
S=[l.split(' ',2) for l in '''h1 none ESSE LADRÃO AQUI/PASSA CORRENDO
h2 whipR DO LADO DO|HOMEM-ARANHA
h3 smash E ELE/NÃO FAZ NADA
h4 smash FOI O PIOR ERRO/DA VIDA DELE
t1 flash ESSA É A|PRIMEIRA HISTÓRIA/DO HOMEM-ARANHA
t2 cut DE 1962
s1 whipL O PETER PARKER/É O NERD DA ESCOLA
s2 cut E TODO MUNDO/ZOA ELE
s3 whipR LEVA FORA|DA SALLY
s4 smash E AINDA É|EMPURRADO/PELO FLASH
f1 fade QUEM GOSTA DELE|DE VERDADE
f2 cut É A TIA MAY
f3 cut E O TIO BEN
f4 smash GUARDA|ESSE NOME
a1 whipL AÍ ELE VAI|SOZINHO/NUMA FEIRA|DE CIÊNCIAS
a2 whipD SÓ QUE UMA ARANHA/DESCE BEM NO MEIO
a3 flash DO RAIO|RADIOATIVO
a4 smash E PICA
a5 smash A MÃO DELE
a6 zoom ELE SAI DE LÁ|TONTO
a7 whipR E UM CARRO/QUASE|ATROPELA ELE
a8 cut O PETER PULA
a9 whipU E GRUDA|NA PAREDE
b1 whipU SOBE O PRÉDIO/EM SEGUNDOS
b2 whipU E AINDA AMASSA/UM CANO DE AÇO/COMO SE FOSSE|PAPEL
b3 zoom E O QUE ELE FAZ/COM ESSE PODER|TODO?
b4 fade SALVA ALGUÉM?
b5 smash NÃO.
b6 whipR VAI ATRÁS|DE DINHEIRO
r1 cut SÃO CEM DÓLARES/PRA QUEM AGUENTAR/TRÊS MINUTOS
r2 whipL COM O ESMAGADOR|HOGAN
r3 smash O PETER JOGA|O CARA
r4 whipR NAS COSTAS
r5 whipU E SOBE NO POSTE/COM ELE
p1 whipD UM PRODUTOR/VÊ AQUILO
p2 whipL E QUER ELE|NA TV
u1 zoom ENTÃO ELE FAZ|UM UNIFORME
u2 whipD INVENTA UM/LANÇADOR|DE TEIA
u3 split E NASCE
u4 flash O|HOMEM-ARANHA
v1 whipU VIRA SENSAÇÃO
v2 flash TODO MUNDO QUER/UM PEDAÇO DELE
e1 zoom E É AÍ|QUE APARECE/AQUELE LADRÃO
e2 whipR O POLICIAL GRITA/PEGA LADRÃO!
e3 whipL O ARANHA/SÓ OLHA
e4 whipR O CARA ENTRA|NO ELEVADOR
e5 smash E FOGE
e6 whipL O POLICIAL COBRA/E ELE RESPONDE
e7 cut AGORA EU SÓ|CUIDO
e8 smash DA MINHA VIDA
n1 fade ATÉ QUE/UMA NOITE/ELE CHEGA|EM CASA
n2 cut E TEM POLÍCIA/NA PORTA
n3 cut MATARAM
n4 cut O TIO BEN
d1 fade O ASSASSINO|TÁ CERCADO/NUM DEPÓSITO|ABANDONADO
d2 smash O PETER VESTE/O UNIFORME
d3 whipR ATRAVESSA|A CIDADE
d4 whipD E PEGA O CARA/NO ESCURO
d5 whipR ARRANCA A ARMA|DELE/COM A TEIA
d6 smash E APAGA ELE/NO SOCO
x1 fade MAS AÍ ELE VÊ/O ROSTO
x2 smash É O MESMO|LADRÃO
x3 flash O MESMO QUE ELE/DEIXOU FUGIR
x4 flash ERA SÓ TER|SEGURADO O CARA/POR ALGUNS|SEGUNDOS
g1 fade E É ASSIM/QUE ELE APRENDE QUE
g2 flash COM GRANDES|PODERES
g3 fade VÊM GRANDES/RESPONSABILIDADES
c1 zoom E VOCÊ?/TERIA PARADO|O LADRÃO?
c2 cut COMENTA AÍ
c3 whipU E SEGUE/PRA NÃO PERDER/A PRÓXIMA HISTÓRIA'''.split('\n')]
GAPS=[(84.0,.55),(85.5,1.15),(97.65,.4),(99.1,.35),(109.2,.5)]
rm=lambda t:t+sum(g for a,g in GAPS if t>=a)
A=json.load(open('asr.json'));i=0;out=[];log=[]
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
j=[o['id'] for o in out].index('n4');out.insert(j+1,dict(id='n5',tr='cut',s=rm(85.45)+.12,caps=[]))
END=rm(114.36)+1.1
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
