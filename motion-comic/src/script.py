import json
# id, [phrases], extra tail seconds, transition INTO the scene
S=[
('hook',["O CHEFE DO|HOMEM-ARANHA","PAGOU POR UM ROBÔ","FEITO PRA CAÇAR ELE"],.15,'none'),
('visor',["E O ROBÔ TEM","A CARA DO CHEFE"],.35,'whipL'),
('kazar',["SÓ QUE ANTES DISSO","O ARANHA QUASE|MORRE AFOGADO"],.15,'zoom'),
('kazar2',["QUEM DERRUBOU ELE","FOI O KAZAR"],.25,'none'),
('zabu',["QUE LARGA UM|DENTES-DE-SABRE","EM CIMA DA POLÍCIA"],.35,'whipR'),
('roof',["NUM TELHADO","O KAZAR ACORDA|O ARANHA"],.15,'whipU'),
('memory',["E A MEMÓRIA|DELE VOLTA"],.35,'flash'),
('ock',["O DOUTOR OCTOPUS","TINHA CONVENCIDO ELE","DE QUE OS DOIS|ERAM PARCEIROS"],.15,'whipL'),
('jjj',["E QUEM MANDOU|O KAZAR ATACAR?","J. JONAH JAMESON"],.4,'whipR'),
('phone',["AÍ O TELEFONE TOCA","É O PROFESSOR SMYTHE"],.15,'split'),
('plan',["COM UM PLANO NOVO","O ESMAGA-ARANHA"],.45,'whipD'),
('radar',["MAIOR, MAIS FORTE","E FAREJA ARANHA|DE LONGE"],.2,'none'),
('fists',["ELE ATRAVESSA|UMA PAREDE"],.3,'whipR'),
('ball',["SÓ PRA PEGAR|UMA ARANHINHA"],.25,'smash'),
('may',["ENQUANTO ISSO","A TIA MAY|TÁ NO HOSPITAL","CHAMANDO PELO PETER"],.3,'fade'),
('fall',["E O ARANHA","TÁ SEM TEIA","TÁ ZONZO"],.15,'whipD'),
('bus',["E VOLTA PRA CASA","DE ÔNIBUS"],.6,'whipL'),
('home',["ELE CHEGA","TIRA A MÁSCARA"],.15,'whipR'),
('sense',["E O SENTIDO|DE ARANHA DISPARA"],.3,'flash'),
('wall',["TEM ALGUÉM","SUBINDO A PAREDE"],.55,'whipL'),
('meet',["É O ROBÔ","COM A CARA|DO JAMESON"],.25,'whipU'),
('kick',["O ARANHA CHUTA ELE","PRA FORA DO PRÉDIO"],.3,'smash'),
('punch',["E ELE NEM SENTE"],.5,'whipR'),
('push',["AÍ O SMYTHE","TOMA O CONTROLE"],.15,'whipL'),
('beam',["E LIGA O RAIO|DA MORTE"],.5,'smash'),
('versus',["O JAMESON QUERIA|ELE PRESO","O SMYTHE QUER|ELE MORTO"],.25,'whipD'),
('garage',["O ARANHA SE ESCONDE","NUMA GARAGEM"],.3,'whipR'),
('rip',["O ROBÔ RASGA|O PORTÃO"],.4,'none'),
('taunt',["ENTÃO ELE PROVOCA"],.75,'flash'),
('viga',["O TIRO PEGA NA VIGA","E O TETO DESABA"],.5,'smash'),
('book',["COM O ROBÔ SOTERRADO","ELE PROCURA O SMYTHE","NA LISTA TELEFÔNICA"],.15,'whipU'),
('list',["SÓ QUE TEM","DUAS DÚZIAS|DE SMYTHE","E SÓ UM É CIENTISTA"],.35,'zoom'),
('crash',["O ROBÔ ESMAGA|A CABINE"],.45,'smash'),
('escape',["MAS ELE JÁ TEM","O ENDEREÇO"],.2,'whipL'),
('lab',["ELE INVADE","O LABORATÓRIO"],.25,'whipR'),
('burst',["O ROBÔ DERRUBA|A PAREDE"],.4,'smash'),
('grab',["NÃO TEM MAIS SAÍDA"],.35,'whipL'),
('freeze',["E DO NADA","O ROBÔ TRAVA"],.6,'flash'),
('panic',["O SMYTHE|APERTA TUDO","E NADA RESPONDE"],.3,'whipR'),
('eyes',["O QUE O ARANHA|ACHOU","NAQUELE LABORATÓRIO?"],.6,'fade'),
('cta',["COMENTA O SEU PALPITE","E SEGUE PRA VER|O FINAL"],.3,'zoom'),
('end',["PARTE 2"],1.5,'smash'),
]
FPS=30;t=0.10;out=[]
for i,(id,ph,tail,tr) in enumerate(S):
    st=t if i else 0; caps=[]; c=t
    for p in ph:
        lines=[]; a=c
        for ln in p.split('|'):
            ws=[]
            for w in ln.split():
                d=.125+.041*len(w); ws.append([w,round(c-st,3)]); c+=d
            lines.append(ws)
        c+=.07; caps.append(dict(a=round(a-st,3),lines=lines))
    e=c+tail; e=round(e*FPS)/FPS
    for k,cp in enumerate(caps): cp['b']=round((caps[k+1]['a'] if k+1<len(caps) else e-st),3)
    out.append(dict(id=id,s=round(st*FPS)/FPS,d=round(e*FPS)/FPS-round(st*FPS)/FPS,tr=tr,caps=caps)); t=e
json.dump(dict(total=t,scenes=out),open('timeline.json','w'),ensure_ascii=False)
print(round(t,2),len(S)); print(' '.join(f"{s['id']}@{s['s']:.1f}+{s['d']:.1f}" for s in out))
