"""usage: 10_charts.py RESULTSDIR"""
import sys,pandas as pd,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
R=sys.argv[1];t=pd.read_csv(R+'/sources_ranked.csv',index_col=0);F=pd.read_csv(R+'/by_family.csv',index_col=0)
SF='#fcfcfb';INK='#0b0b0b';MU='#52514e';GR='#e1e0d9';BL='#257de0';AX='#a9a89f'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'figure.facecolor':SF,'axes.facecolor':SF,'text.color':INK,'axes.labelcolor':MU,'xtick.color':MU,'ytick.color':INK})
def base(ax):
    for s in ('top','right','left'): ax.spines[s].set_visible(False)
    ax.spines['bottom'].set_color(GR);ax.tick_params(length=0);ax.grid(axis='x',color=GR,lw=.8);ax.set_axisbelow(True)
d=t.sort_values('skill');y=range(len(d));f,ax=plt.subplots(figsize=(9.5,3.9));base(ax)
ax.axvline(0,color=AX,lw=1.4);ax.hlines(y,(d.skill-1.96*d.skill_se)*100,(d.skill+1.96*d.skill_se)*100,color=BL,lw=2,alpha=.55)
ax.scatter(d.skill*100,y,s=74,color=BL,edgecolor=SF,lw=1.5,zorder=3)
for i,(a,b) in enumerate(zip(d.right,d.exp_right)): ax.text(29,i,f'{a*100:.0f}% vs {b*100:.0f}%',ha='right',va='center')
ax.text(29,len(d)-.45,'Right vs expected',ha='right',color=MU,fontsize=9);ax.text(0,len(d)-.45,'no skill',ha='center',color=MU,fontsize=9,bbox=dict(fc=SF,ec='none',pad=1))
ax.set_yticks(list(y),[f'{b}  ({int(n)})' for b,n in zip(d.index,d.dir_calls)]);ax.set_xlim(-17,29.5);ax.set_xticks(range(-15,20,5));ax.set_ylim(-.5,len(d)-.2)
ax.set_xlabel('Points above or below the expected rate, with 95% ranges. Calls in brackets.')
f.suptitle('No source gets direction right reliably more often than chance',x=.02,ha='left',fontsize=14,fontweight='bold');f.tight_layout(rect=(0,0,1,.97));f.savefig(R+'/chart1_direction.png',dpi=160)
L={'sold or range':'Sold options, range bets','futures':'Futures','spread or other':'Spreads and other combinations','bought option':'Bought options'}
d=F.loc[['bought option','spread or other','futures','sold or range']];y=range(4);f,a=plt.subplots(1,2,figsize=(9.5,3.7),sharey=True)
for ax in a: base(ax)
a[0].barh(y,d.profitable*100,height=.42,color=BL)
for i,v in enumerate(d.profitable): a[0].text(v*100+1.5,i,f'{v*100:.0f}%',va='center')
a[0].set_xlim(0,100);a[0].xaxis.set_major_formatter('{x:.0f}%');a[0].set_title('Trades that made money',loc='left',fontsize=10.5,color=MU)
a[0].set_yticks(list(y),[f'{L[k]}  ({int(n)})' for k,n in zip(d.index,d.trades)])
a[1].axvline(0,color=AX,lw=1.4);a[1].hlines(y,(d.mean_pnl-1.96*d.pnl_se)*100,(d.mean_pnl+1.96*d.pnl_se)*100,color=BL,lw=2,alpha=.55);a[1].scatter(d.mean_pnl*100,y,s=74,color=BL,edgecolor=SF,lw=1.5,zorder=3)
for i,v in enumerate(d.mean_pnl): a[1].text(v*100,i+.2,f'{v*100:+.2f}%',ha='center',fontsize=9,bbox=dict(fc=SF,ec='none',pad=1))
a[1].xaxis.set_major_formatter('{x:g}%');a[1].set_title('Average, % of contract value, 95% range',loc='left',fontsize=10.5,color=MU);a[1].set_ylim(-.5,3.5)
f.suptitle('A high win rate did not mean a profit',x=.02,ha='left',fontsize=14,fontweight='bold');f.tight_layout(rect=(0,0,1,.97));f.savefig(R+'/chart2_trade_type.png',dpi=160)
