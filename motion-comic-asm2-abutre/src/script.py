import json,re
S=[l.split(' ',2) for l in '''a1 cut O HOMEM-ARANHA|TÁ PRESO/NUMA CAIXA|D'ÁGUA.
a2 zoom SEM TEIA./SEM SAÍDA.
a3 whipU E QUEM JOGOU|ELE LÁ FOI
a4 smash UM VELHO CARECA/FANTASIADO|DE PASSARINHO!
b1 whipR ESSE É|O ABUTRE.
b2 cloud VOA|EM SILÊNCIO,
b3 whipL ROUBA/E SOME.
c1 whipL UMA FOTO DELE/VALE UMA|FORTUNA.
c2 whipR E O PETER,/DURO COMO|SEMPRE,
c3 whipR PEGA A CÂMERA|DO TIO BEN
c4 whipU E VAI ATRÁS.
d1 whipL ELE PREPARA|A FOTO PERFEITA/E…
d2 cut CADÊ ELE?
d3 smash PÁ!/PANCADA|POR TRÁS
d4 whipR E DIRETO/PRA CAIXA|D'ÁGUA!
e1 zoom A TEIA|ACABOU.
e2 whipU A PAREDE|ESCORREGA.
e3 whipD ENTÃO ELE|MERGULHA,
e4 whipD PEGA IMPULSO|NO FUNDO E
e5 smash PULA
e6 whipU PRA FORA!
f1 cloud E AINDA VENDE|AS FOTOS/PRO JAMESON,
f2 whipL O CARA QUE|MAIS ODEIA/O HOMEM-ARANHA!
g1 zoom AÍ O ABUTRE|AVISA:
g2 cut VAI ROUBAR|OS DIAMANTES/NA CARA|DA POLÍCIA.
g3 whipU TODO MUNDO FICA/OLHANDO|PRO CÉU
g4 smash E ELE SAI|DO BUEIRO!
h1 whipD PEGA TUDO,/FOGE PELO|ESGOTO
h2 whipL E SAI VOANDO|PELO METRÔ!
i1 whipR O ARANHA|VAI ATRÁS,
i2 smash CAI DO PRÉDIO,
i3 whipD MAS PRENDE|A TEIA/NO PÉ DO VILÃO!
i4 zoom E DESSA VEZ|ELE TROUXE/UM APARELHINHO,
i5 cut APERTA|O BOTÃO
i6 smash E AS ASAS|PARAM!
j1 whipL O SEGREDO|DO VOO/ERA MAGNETISMO.
j2 whipR E O PETER CRIOU/UM INVERSOR|ANTIMAGNÉTICO!
k1 whipD O ABUTRE|DESCE RODANDO
k2 whipD E ACABA PRESO.
k3 whipL E O POLICIAL|AINDA PERGUNTA:/ACABOU|O ALPISTE?
l1 cloud COM AS|NOVAS FOTOS,
l2 whipL O PETER PAGA|UM ANO DE ALUGUEL/PRA TIA MAY!
m1 fade MAS, NA CELA,/O ABUTRE|JÁ PLANEJA/ASAS NOVAS…
n1 zoom SE INSCREVE NO|COMICS CONTADOR,
n2 cloud PORQUE|NA PRÓXIMA/O ARANHA ENCARA/O TERRÍVEL|CONSERTADOR!'''.split('\n')]
A=json.load(open('asr.json'))
FIX={'Mei.':'May.'}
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
END=74.6
for a,b in zip(out,out[1:]+[None]):
    e=b['s'] if b else END;a['d']=round(e-a['s'],3);q=[]
    for L in a['caps']:q.append(dict(a=L[0][0][1]-a['s'],lines=[[[w,t-a['s']] for w,t in r] for r in L]))
    for x,y in zip(q,q[1:]+[None]):x['b']=y['a'] if y else a['d']
    a['caps']=q
json.dump(dict(scenes=out,total=END,gaps=[]),open('timeline.json','w'),ensure_ascii=False)
print(' '.join(f"{o['id']}:{o['s']:.2f}/{o['d']:.2f}" for o in out));print([l for l in log if nz(l[0])!=nz(l[1])])
