import csv,pathlib,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
p=pathlib.Path(__file__).resolve().parent
# The source data CSV files are included in the evidence directory.
data=p if (p/'archived_runs.csv').exists() else p/'package'/'evidence'
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(figsize=(6.2,3.05)); ax.set_xlim(0,12);ax.set_ylim(0,6);ax.axis('off')
def box(x,y,w,h,t,fc,ec='#536273'):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.06,rounding_size=0.13',fc=fc,ec=ec,lw=1.1));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=9,linespacing=1.25)
def arrow(x1,y1,x2,y2,c='#475569'):
 ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>',mutation_scale=12,lw=1.05,color=c))
ax.text(3,5.65,'(a) Native execution',weight='bold',ha='center',fontsize=10)
ax.text(9,5.65,'(b) SGX execution',weight='bold',ha='center',fontsize=10)
for x in [1.0,7.0]:
 box(x,4.25,4,0.94,'Host application\nPlaintext test record','#e8f4fb')
 arrow(x+2,4.21,x+2,3.46)
box(1,2.36,4,1.05,'Native projection\nOrdinary process memory','#e3e8ef')
box(7,2.36,4,1.05,'SGX enclave\nTACL field projection','#e7f7ec','#29734b')
ax.text(9.23,3.78,'ECALL',color='#b4423a',fontsize=8.5)
arrow(3,2.29,3,1.55);arrow(9,2.29,9,1.55)
for x in [1.0,7.0]:box(x,0.52,4,.98,'Host application\nReturned shadow view','#e8f4fb')
ax.text(9.25,1.91,'Copy out',color='#b4423a',fontsize=8.5)
ax.text(6,.05,'SGX memory protection applies to enclave-resident data.',ha='center',fontsize=8.5,color='#475569')
fig.savefig(p/'workflow.pdf',bbox_inches='tight',pad_inches=.035);plt.close(fig)
r=list(csv.DictReader(open(data/'archived_runs.csv')));a=np.array([float(x['mean_us']) for x in r]);op=np.array([float(x['ops_per_s']) for x in r])
fig,axs=plt.subplots(1,2,figsize=(6.1,2.45),gridspec_kw={'width_ratios':[1.4,1]})
ax=axs[0];ax.plot(np.arange(1,len(a)+1),a,'o-',lw=.75,ms=2.5,color='#236394');ax.axhline(a.mean(),color='#444',ls='--',lw=.9,label=f'Mean = {a.mean():.3f} µs');ax.set(xlabel='Benchmark run',ylabel='Mean latency (µs)',ylim=(8.74,9.28));ax.legend(loc='upper left',fontsize=7.5,frameon=False);ax.grid(alpha=.18)
ax=axs[1];s=np.sort(a);ax.step(s,np.arange(1,101)/100,where='post',color='#236394',lw=1.6);ax.axvline(s[98],color='#975d33',ls='--',lw=.8,label='P99 = 9.215 µs');ax.set(xlabel='Run mean (µs)',ylabel='Empirical CDF',ylim=(0,1.04),xlim=(8.74,9.28));ax.legend(loc='lower right',fontsize=8.3,frameon=False);ax.grid(alpha=.18)
fig.tight_layout(pad=.5);fig.savefig(p/'latency_distribution.pdf',bbox_inches='tight',pad_inches=.03);plt.close(fig)
fig,ax=plt.subplots(figsize=(5.75,2.6));ax.axhspan(op.mean()-op.std(ddof=1),op.mean()+op.std(ddof=1),color='#fbcbc9',alpha=.55,label='Mean ± 1 SD');ax.plot(np.arange(1,len(op)+1),op,'o-',color='#2878b8',lw=.85,ms=2.7,label='Benchmark throughput');ax.axhline(op.mean(),color='#c63d38',ls='--',lw=1,label=f'Mean: {op.mean():,.0f}');ax.set(xlabel='Benchmark run',ylabel='Attempted operations/s',xlim=(1,100));ax.grid(alpha=.2);ax.legend(loc='lower left',fontsize=7.5,frameon=True,ncol=2);fig.tight_layout(pad=.5);fig.savefig(p/'throughput_stability.pdf',bbox_inches='tight',pad_inches=.03);plt.close(fig)
r=list(csv.DictReader(open(data/'native_trials.csv')));a=np.array([float(x['direct_us'])*1000 for x in r]);b=np.array([float(x['copy_wrapper_us'])*1000 for x in r]);fig,ax=plt.subplots(figsize=(4.55,2.45))
for i in range(len(a)):ax.plot([0,1],[a[i],b[i]],'-o',lw=.8,ms=3,color='#8194aa',alpha=.7)
for x,v,c in [(0,a,'#236394'),(1,b,'#975d33')]: ax.plot([x-.16,x+.16],[np.median(v)]*2,color=c,lw=3,zorder=5);ax.text(x+.19,np.median(v),f'{np.median(v):.1f}',color=c,va='center',ha='left',fontsize=8.5)
ax.set(xlim=(-.3,1.48),xticks=[0,1],xticklabels=['Direct native','Native copy wrapper'],ylabel='Trial mean (ns/op)',ylim=(45,140));ax.grid(axis='y',alpha=.2);fig.tight_layout(pad=.4);fig.savefig(p/'native_paired.pdf',bbox_inches='tight',pad_inches=.03);plt.close(fig)
