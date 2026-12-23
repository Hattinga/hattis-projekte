"""Flat white glyphs, drawn at 8x. python glyphs.py"""
from PIL import Image,ImageDraw
import os,math
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/'); S=1024; W='white'
def new(): im=Image.new('RGBA',(S,S),(255,255,255,0)); return im,ImageDraw.Draw(im)
def save(im,n): im.resize((256,256),Image.LANCZOS).save(O+n+'.png')
def ln(d,p,w=84,c=W):
    d.line(p,fill=c,width=w,joint='curve')
    for x,y in(p[0],p[-1]): d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c)
# coin (coloured)
im,d=new(); d.ellipse((60,60,964,964),fill='#D98A12'); d.ellipse((60,30,964,934),fill='#FFBF50'); d.ellipse((150,120,874,844),fill='#F6A623'); d.ellipse((170,150,854,834),fill='#FFD27A')
pts=[(512+190*math.cos(math.radians(a)),385-0+120*math.sin(math.radians(a))) for a in range(-25,-271,-5)]+[(512+190*math.cos(math.radians(a)),605+110*math.sin(math.radians(a))) for a in range(-90,156,5)]
ln(d,pts,80,'#A65F00'); ln(d,[(512,215),(512,770)],62,'#A65F00'); save(im,'Coin')
im,d=new(); ln(d,[(250,250),(774,774)],110); ln(d,[(774,250),(250,774)],110); save(im,'Close')
im,d=new(); ln(d,[(220,540),(430,750),(810,300)],110); save(im,'Check')
im,d=new(); d.ellipse((120,120,904,904),outline=W,width=64); d.ellipse((330,120,694,904),outline=W,width=56); d.line((140,512,884,512),fill=W,width=56); d.arc((150,-190,874,370),25,155,fill=W,width=50); d.arc((150,654,874,1214),205,335,fill=W,width=50); save(im,'Globe')
im,d=new()                                          # recover: turning arrow
d.arc((170,170,854,854),-50,230,fill=W,width=96); d.polygon([(560,40),(890,250),(560,440)],fill=W); save(im,'Recover')
im,d=new()                                          # hand
for x,t in((330,250),(450,170),(570,190),(690,280)): ln(d,[(x,t),(x,600)],100)
d.rounded_rectangle((280,480,740,900),150,fill=W); ln(d,[(200,560),(330,740)],100); save(im,'Hand')
im,d=new()                                          # shop front
d.rounded_rectangle((180,420,844,880),40,fill=W); d.polygon([(200,150),(824,150),(920,400),(104,400)],fill=W)
for i in range(4): x=104+i*204; d.pieslice((x,300,x+204,504),0,180,fill=W)
d.rectangle((250,580,500,880),fill=(0,0,0,0)); d.rounded_rectangle((570,580,770,740),16,fill=(0,0,0,0)); save(im,'Market')
im,d=new()                                          # dealer: price tag
d.polygon([(130,480),(480,130),(860,130),(894,164),(894,544),(544,894)],fill=W); ln(d,[(480,150),(860,150)],40); d.ellipse((690,220,804,334),fill=(0,0,0,0)); save(im,'Dealer')
im,d=new()                                          # padlock
d.arc((300,110,724,640),180,360,fill=W,width=90); d.rounded_rectangle((210,440,814,900),70,fill=W); d.ellipse((450,580,574,704),fill=(0,0,0,0)); d.rectangle((487,660,537,790),fill=(0,0,0,0)); save(im,'Lock')
im,d=new()                                          # tap
d.ellipse((150,150,874,874),outline=W,width=70); d.ellipse((350,350,674,674),fill=W); save(im,'Tap')
im,d=new(); d.polygon([(512,90),(880,890),(512,700),(144,890)],fill=W); save(im,'Arrow')
# gem (coloured)
im,d=new(); top=[(270,190),(754,190),(944,430),(80,430)]
d.polygon(top,fill='#7DEBE0'); d.polygon([(80,430),(944,430),(512,900)],fill='#22B8B0')
d.polygon([(330,430),(694,430),(512,900)],fill='#4FD8CC'); d.polygon([(270,190),(330,430),(80,430)],fill='#4FD8CC'); d.polygon([(754,190),(944,430),(694,430)],fill='#4FD8CC')
d.polygon([(512,190),(694,430),(330,430)],fill='#CFFBF5'); save(im,'Gem')
