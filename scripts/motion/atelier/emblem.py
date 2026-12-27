"""Tidal diadem, the resource selector icon."""
from surface import *
def crest():
    s=Surface('mark','0c2032',163)
    s.tint('117275',np.exp(-.0018*r*r))
    s.tone(cloud('malachite')*5)
    for rr in (24,26.5):
        gild(s,line(r-rr,1.15)*cut(17-y),.25)
    gild(s,trace(x,Y,[(0,57),(15,43),(24,28),(12,35),(9,30),(0,39)],1.75))
    gild(s,trace(x,Y,[(0,45),(16,28),(21,16),(12,23),(8,21),(0,7)],2))
    gild(s,trace(x,Y,[(0,45),(0,34),(7,26),(0,12)],2))
    gild(s,line((x+y)-34,1.5)*band(x,16,23))
    s.tint('bdfdf1',cut(x+np.abs(Y-26)*.5-3.6))
    s.z+=cut(x+np.abs(Y-26)*.5-3.6)
    gild(s,trace(x,Y,[(24,10),(28,10),(28,14)],1.55))
    return bytes_png(s.frames()[''])
