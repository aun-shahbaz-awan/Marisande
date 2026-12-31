"""Average colours of every material. Used for bounced light; the site has the full materials."""
def hx(h): 
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return tuple(((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in c)
M={
 # ship outside
 'hull':dict(c=hx('#12423f'),r=.35),'boot':dict(c=hx('#8e3527'),r=.6),'stripe':dict(c=hx('#e8e6da'),r=.35),'white':dict(c=hx('#e9e9e2'),r=.45),
 'teak':dict(c=hx('#a9855c'),r=.7),'glass':dict(c=(.05,.08,.09),r=.05,glass=1,nobake=1),'win':dict(c=(.02,.035,.04),r=.05,nobake=1),'steel':dict(c=hx('#c9cdcb'),r=.3,m=1),'dark':dict(c=hx('#1d2322'),r=.5),
 'foredeck':dict(c=hx('#47625c'),r=.8),'buff':dict(c=hx('#dd9a3c'),r=.45),'orange':dict(c=hx('#e0672a'),r=.45),'canvas':dict(c=hx('#e6dfcd'),r=.9),'name':dict(c=hx('#e8e6da'),nobake=1),'funnelmark':dict(c=hx('#e8e6da'),nobake=1),
 'lamp':dict(c=(1,.9,.75),e=6,ec=(1,.8,.55)),'grey':dict(c=hx('#9aa39f'),r=.6),'rope':dict(c=hx('#c2b38f'),r=.95),
}
# ---- inside
M.update({k:dict(c=hx(v)) for k,v in dict(walnut='#5a3a26',walnutGloss='#4c3020',oak='#b8986e',ebony='#2a1f1a',parquet='#7e563a',marble='#dedacd',marbleGreen='#1f463f',travertine='#cdbfa4',terrazzo='#cfcabc',tile='#1f6a61',tileWhite='#dcdcd4',
 bed='#e6e2d8',linen='#bdb39f',linenGreen='#2c554d',linenBuff='#b9843f',linenRust='#8f4430',boucle='#cdc3b0',velvetGreen='#1c4a43',velvetRust='#7f3828',velvetBuff='#a5732b',velvetRed='#5f1917',leather='#6d4329',leatherCream='#b9ab90',
 carpet='#1f4a44',carpetRoom='#b3a78f',carpetTheatre='#5c211d',rug='#bdb197',curtain='#81948c',wall='#d2cab8',wallGreen='#2f534b',wallNight='#1b3030',wallPanel='#c0b59d',ceil='#e2ded4',lacquer='#dcd8cc',lacquerGreen='#173f3a',black='#141716',blackGloss='#0c0e0e',
 brass='#a8813f',chrome='#b8bcbc',bronze='#5a4029',ceramic='#dcd9d0',ceramicGreen='#2a5c53',clay='#a9623f',paper='#e2dccd',food1='#a86030',food2='#5d7336',wine='#3a0c14',mirrorback='#888888',leaf='#2f4c25',art='#8a8676',soil='#2b2119',screenbk='#0c0c0c').items()})
M.update(clear=dict(c=(1,1,1),glass=1,nobake=1),frost=dict(c=(.9,.95,.93),glass=1,nobake=1),mirror=dict(c=(.55,.57,.56),nobake=1),screen=dict(c=(.01,.01,.01),nobake=1),sheer=dict(c=(.85,.83,.78),glass=1,nobake=1),water=dict(c=(.03,.2,.19),nobake=1),art=dict(c=hx('#8a8676'),nobake=1),
 shade=dict(c=(.9,.8,.6),e=1.5,ec=(1,.74,.44),nobake=1),led=dict(c=(1,.9,.75),e=5,ec=(1,.74,.46),nobake=1),bulb=dict(c=(1,.9,.75),e=9,ec=(1,.78,.5),nobake=1),stageglow=dict(c=(1,1,1),nobake=1),daywall=dict(c=(1,1,1),nobake=1),bannerdeck=dict(c=(.8,.8,.8),nobake=1))
