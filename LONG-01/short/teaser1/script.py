# 予告編1（かっこいい版）。止まる直前で真っ暗にして、結果は本編で。書き方は ../../draft/script.py と同じ
V=lambda s,**k:['vcg',dict(s=s,**k)]
T1,T3=.029333,.409;L=[]
SLOW=2.0;CUT=51/24   # CUT=最後のスローを見せる秒数（最後の1枚に当たる前で切る）
def s(who,cap,tts=None,pre=.25,v=None,b=None,**k):L.append((who,cap,tts or str(cap).replace('\n',''),pre,v,b,k))
L.append(('#','予告編1'))
# りきの希望: 最初は猫がお母さんの膝で甘えているだけ（しゃべらない）。小さい字で、このあと何をするかだけ出す
s('-',2.6,v=['room',dict(cam='lap',goro=1)],b='none',fx='purr')
s('w','ゾルトラーク。','ゾルトラーク。',.05,V('M'),'none',soft=1,fx='beam:1.75')
s('o','止まれえええ！','とまれえええ！',.25,big=1)
s('-',1.1)
s('n','人類は、本気で\n防御魔法を作ろうとした。','人類は、本気で、ぼうぎょ魔法を、作ろうとした。',.1,['title',dict(t=1)],'brief2',fx='hit')
s('n','風。','かぜ。',.12,['fail',dict(n=1)],fx='thud')
s('n','光。','ひかり。',.12,['fail',dict(n=2)],fx='thud')
s('n','音。','おと。',.12,['fail',dict(n=3)],fx='thud')
s('-',1.5,v=['egg',dict(a=.3)],b='none',fx='egghit:.45')
s('n','全部、失敗。','ぜんぶ、失敗。',.0)
s('n','最後の相手は、\n時速144キロの野球ボール。','最後の相手は、時速ひゃくよんじゅうよんキロの、やきゅうボール。',.25,V('X',k=4),'brief',fx='hit')
s('n','迎え撃つのは、86枚の盾。','迎え撃つのは、八十六枚の、たて。',.25,V('G',t=1),fx='lights')
s('-',.35)
s('-',SLOW,v=V('P',half=1),b='none',fx=f'stack:-.004:{T1}:{SLOW}')
s('-',20/24,fx=f'stack:{T1}:{T3}:{20/24}')
s('-',CUT,fx=f'stack:{T3}:{T3+CUT/60}:{CUT}')
s('-',.7,v=['black',{}],fx='blackout')
s('n','止まるのか。','とまるのか。',.0,['end',{}])
s('n','続きは、本編で！','続きは、ほんぺんで！',.35,fx='hit')
s('-',.5)
s('-',1.2,v=['room',dict(cam='eggplay')],b='none',fx='paw')   # 猫が卵をつつく→画面の外で割れる→真顔
s('-',1.1,fx='egg')
