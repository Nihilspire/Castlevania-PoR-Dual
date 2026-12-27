"""measure.py [NAME BIN]: draws (if needed) and measures every frame. Work: ~/por-work/pass-lcd
Numbers as the first pass had them (blocks of 8 DS pixels, under the HUD), on DS-pixel averages; the border beside a narrow room is left out."""
import os,sys,glob,json,subprocess,struct,numpy as np
from concurrent.futures import ProcessPoolExecutor
D=os.path.expanduser('~/por-work/pass69/'); FR=os.path.expanduser('~/por-work/pass/f/')
VN=('plain','light','plcd','llcd','all')
def lum(a): return a@np.array([.299,.587,.114])
def read(path):
    b=open(path,'rb').read(); o=0
    while o<len(b):
        n=b[o:o+32].split(b'\0')[0].decode(); gw,r,ol,or_=struct.unpack('<4i',b[o+32:o+48]); cl=struct.unpack('<5f',b[o+48:o+68]); ab=b[o+68:o+368].split(b'\0')[0].decode('ascii','replace'); o+=368
        N=gw*192*3; im=[np.frombuffer(b,np.uint8,N,o+i*N).reshape(192,gw,3) for i in range(5)]; o+=5*N
        yield n,gw,r,ol,or_,cl,ab,im
def cmp(a,z):
    la,lz=lum(a),lum(z); H=slice(34,None); h,w=la.shape
    g=lambda v: v[:h//12*12,:w//16*16].reshape(h//12,12,w//16,16).mean((1,3))
    ga,gz=g(la)[3:],g(lz)[3:]; d=gz-ga
    ch=lambda v:(v[H].max(2)-v[H].min(2)).mean()
    # contrast in small: the spread inside each block
    s=lambda v: np.sqrt(np.maximum(0,g(v*v)-g(v)**2))[3:]
    sa,sz=s(la),s(lz); m=sa>6
    A=a[H].reshape(-1,3).mean(0); Z=z[H].reshape(-1,3).mean(0)
    # washed out: dark pixels made lighter (mean over what is under 24 in a)
    dk=la[H]<24
    return dict(la=la[H].mean(),lz=lz[H].mean(),up=d.max(),upat=[int(v) for v in np.unravel_index(d.argmax(),d.shape)],dn=d.min(),wash=np.percentile(lz[H],5)-np.percentile(la[H],5),
        lift=float((lz[H]-la[H])[dk].mean()) if dk.sum()>200 else 0,dkarea=float(dk.mean()*100),
        white=float(((z[H].min(2)>215).mean()-(a[H].min(2)>215).mean())*100),full=float(((lz[H]>225).mean()-(la[H]>225).mean())*100),
        flat=float(lz[H].std()/max(4,la[H].std())),det=float((sz[m].mean()/sa[m].mean())) if m.sum()>4 else 1.,chroma=float(ch(z)-ch(a)),
        rg=float((Z[0]/max(1,Z.mean()))-(A[0]/max(1,A.mean()))),gg=float((Z[1]/max(1,Z.mean()))-(A[1]/max(1,A.mean()))),bg=float((Z[2]/max(1,Z.mean()))-(A[2]/max(1,A.mean()))))
def go(j):
    k,part,exe,out,keep=j; p=out+'%03d.bin'%k
    r=subprocess.run(['nice',exe,p]+part,capture_output=True,text=True,env=dict(os.environ,LP_NUM_THREADS='2')); msg=[l for l in r.stdout.split('\n') if l]
    R=[]
    for n,gw,rr,ol,or_,cl,ab,im in read(p):
        im=[i[:,ol:gw-or_].astype(float) for i in im]; x=dict(n=n,r=rr,ol=ol,or_=or_,clip=cl,ab=ab,mean=im[1].mean())
        for nm,a,z in (('fx',0,1),('fxlcd',2,3),('lcd',0,2),('lcdonfx',1,3),('tot',0,3),('all',0,4),('smooth',4,1)): x[nm]={q:(float(v) if not isinstance(v,list) else v) for q,v in cmp(im[a],im[z]).items()}
        R.append(x)
        if keep: np.savez_compressed(D+'px/%s.npz'%n,ol=ol,or_=or_,**{v:i for v,i in zip(VN,[i.astype(np.uint8) for i in im])})
    os.remove(p); return R,msg
def run(name,exe,fs,keep):
    out=D+'tmp_%s_'%name; os.makedirs(D+'px',exist_ok=True)
    P=[(k,fs[i:i+20],exe,out,keep) for k,i in enumerate(range(0,len(fs),20))]; R=[]
    with ProcessPoolExecutor(8) as e:
        for r,m in e.map(go,P): R+=r; [print(l) for l in m]
    json.dump(R,open(D+name+'.json','w')); return R
if __name__=='__main__':
    fs=sorted(glob.glob(FR+'*.frm')); R=run('m',D+'bin/base',fs,True); print(len(fs),'frames, measured',len(R),'not drawn with the modes',[x['n'] for x in R if x['r']!=2][:20],sum(x['r']!=2 for x in R))
