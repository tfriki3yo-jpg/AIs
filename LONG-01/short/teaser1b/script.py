# 予告編1の見積書版: 先に魔法をぶつけて、急に静かな部屋（膝の猫と、見積書を見るお母さん）へ。続きは ../teaser1 と同じ
import os
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../teaser1/script.py')).read()
a="s('-',2.6,v=['room',dict(cam='lap',goro=1)],b='none',fx='purr')";c="big=1)\ns('-',1.1)\n"
assert a in t and t.count(c)==1
t=t.replace(a,"pass").replace(c,"""big=1)
s('-',.8)
s('w','……2480万円？','にせんよんひゃくはちじゅうまんえん？',.3,['room',dict(cam='lap',goro=1,bill=1)],'none',fx='purr',kana="ニセンヨ'ンヒャク/ハチジュウマ'ンエン？",sp=1.5)
s('-',.35)
""")
exec(t)
