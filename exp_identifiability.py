import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy import stats
from numpy.linalg import lstsq
rng = np.random.default_rng(0)

def gaussianize(Z):
    Z=np.asarray(Z,float); Z=Z[:,None] if Z.ndim==1 else Z
    R=np.empty_like(Z); n=Z.shape[0]
    for j in range(Z.shape[1]):
        ranks=np.argsort(np.argsort(Z[:,j])); R[:,j]=stats.norm.ppf((ranks+0.5)/n)
    return R
def lin_identify(Z,R):
    Zc=(Z-Z.mean(0))/Z.std(0)
    A=np.hstack([R,np.ones((R.shape[0],1))]); W,_,_,_=lstsq(A,Zc,rcond=None); pred=A@W
    r2=1-((Zc-pred)**2).sum()/((Zc-Zc.mean(0))**2).sum()
    return float(r2),float(np.sqrt(((Zc-pred)**2).mean()))

# A: synthetic sweep
betas=[1.0,1.3,1.6,2.0,2.5,3.5,5.0,8.0]; A=[]
for b in betas:
    z=stats.gennorm.rvs(b,size=40000,random_state=rng); z=(z-z.mean())/z.std()
    ek=float(stats.kurtosis(z)); r2,_=lin_identify(z[:,None],gaussianize(z)); A.append((ek,r2))
A.sort()
# B: real systems
files=[("SHO","sho.npz"),("Billiards","billiards.npz"),("Orbital","orbital.npz"),
       ("Laminar","laminar.npz"),("Lorenz-96","lorenz96.npz"),("Quantum SHO","quantum_ho.npz"),
       ("Lorenz","lorenz_attractor.npz")]
regime={"SHO":0,"Billiards":0,"Orbital":0,"Laminar":0,"Quantum SHO":0,"Lorenz-96":1,"Lorenz":1}
B=[]
for name,fn in files:
    d=np.load("artifacts_fixed/"+fn); Z=d["trajectory"]; Z=Z[::max(1,Z.shape[0]//10000)]
    sd=Z.std(0); Z=Z[:,sd>1e-9*max(sd.max(),1e-12)]
    ng=float(d["non_gaussianity"]); r2,rr=lin_identify(Z,gaussianize(Z))
    B.append((name,ng,r2,rr,regime[name]))
B.sort(key=lambda x:-x[2])

plt.rcParams.update({"font.family":"serif","font.size":11,"figure.facecolor":"white","axes.facecolor":"white"})
PGSA,RED,GREY,NEUT="#1a5276","#c0392b","#95a5a6","#2c3e50"
fig,(ax1,ax2)=plt.subplots(1,2,figsize=(11,4.5))

# panel a: controlled sweep, signed excess kurtosis
xs=[e for e,_ in A]; ys=[r for _,r in A]
ax1.plot(xs,ys,"-",color=GREY,lw=1.3,zorder=2)
ax1.scatter(xs,ys,s=44,facecolor="white",edgecolor=NEUT,lw=1.3,zorder=3)
ax1.axvline(0,color=PGSA,ls="--",lw=1,alpha=.6); ax1.text(0.05,0.905,"Gaussian",color=PGSA,fontsize=8,rotation=90,va="bottom")
ax1.set_xlabel("Excess kurtosis of latent"); ax1.set_ylabel("Linear identifiability $R^2$")
ax1.set_title("(a) Controlled generalized-normal sweep",fontsize=11)
ax1.set_ylim(0.90,1.005); ax1.grid(True,color="#ecf0f1",zorder=0)

# panel b: real systems
for name,ng,r2,rr,reg in B:
    c=PGSA if reg==0 else RED
    ax2.scatter(ng,r2,s=72,color=c,edgecolor="white",lw=.8,zorder=3)
ax2.annotate("chaotic: Lorenz, Lorenz-96\n(near-Gaussian, Lyapunov-limited)",(0.566,0.991),
             xytext=(0.70,0.965),fontsize=8,color=NEUT,
             arrowprops=dict(arrowstyle="-",color=GREY,lw=.8))
ax2.annotate("non-chaotic: SHO, Quantum SHO,\nBilliards, Laminar, Orbital",(1.47,0.901),
             xytext=(0.95,0.93),fontsize=8,color=NEUT,
             arrowprops=dict(arrowstyle="-",color=GREY,lw=.8))
ax2.set_xlabel("Non-Gaussianity  (|excess kurtosis|, Table 1)"); ax2.set_ylabel("Linear identifiability $R^2$")
ax2.set_title("(b) Seven physical systems",fontsize=11)
ax2.set_ylim(0.85,1.01); ax2.set_xlim(0.3,1.75); ax2.grid(True,color="#ecf0f1",zorder=0)
from matplotlib.lines import Line2D
ax2.legend(handles=[Line2D([0],[0],marker='o',color='w',markerfacecolor=PGSA,markersize=8,label='non-chaotic'),
                    Line2D([0],[0],marker='o',color='w',markerfacecolor=RED,markersize=8,label='chaotic')],
           frameon=False,fontsize=8.5,loc="lower left")
plt.tight_layout()
plt.savefig("figures/fig_identifiability_measured.png",dpi=180,bbox_inches="tight")

# results table (markdown + latex rows)
print("system        non-Gaussianity   linId_R2   resid_rms")
for name,ng,r2,rr,reg in B: print(f"{name:<13} {ng:>10.3f} {r2:>11.4f} {rr:>10.3f}")
json.dump({"sweep":A,"systems":[(n,ng,r2,rr) for n,ng,r2,rr,_ in B]},open("identifiability_results.json","w"),indent=1)
print("\nsaved 2-panel figure + identifiability_results.json")
