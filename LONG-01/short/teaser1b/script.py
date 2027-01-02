# 予告編1の別の始まり方: 膝の猫をなでながら、お母さんが見積書を見る。続きは ../teaser1 と同じ
import os
t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../teaser1/script.py')).read()
a="s('-',2.6,v=['room',dict(cam='lap',goro=1)],b='none',fx='purr')";assert a in t
exec(t.replace(a,"""s('w','約2480万円？','やく、にせんよんひゃくはちじゅうまんえん？',.45,['room',dict(cam='lap',goro=1,bill=1)],'none',fx='purr')
s('-',.45)"""))
