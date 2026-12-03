"""Generate original Task1 exercise figures from explicit fictional datasets.
Requires matplotlib3.11.2; installed outside repository. No network or DB writes.
"""
from pathlib import Path
import json,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,FancyBboxPatch,FancyArrowPatch
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT.parents[2]/'public/content/en'
EVIDENCE=ROOT/'practice/runtime-evidence/b4'
DATA={
 'line':{'years':[2000,2010,2020],'unit':'percentage of households','A':[10,50,90],'B':[5,30,60],'C':[20,45,75]},
 'bar':{'modes':['Walking','Bicycle','Bus','Car'],'2020':[20,15,25,40],'2025':[25,25,30,20],'unit':'percentage of journeys'},
 'pie':{'categories':['Paper','Digital','Other'],'2019':[55,25,20],'2025':[30,50,20],'unit':'percentage of submissions'},
 'table':{'activities':['Vocabulary','Grammar','Reading','Peer review'],'Before':[5,3,2,0],'After':[3,2,3,2],'unit':'hours per week; total10each'},
 'process':{'stages':['Collect used paper','Sort paper','Shred paper','Mix with water','Dry and roll'],'kind':'simplified fictional sequence;not an industrial specification'},
 'map':{'orientation':'North up;not to scale','fixed':['Entrance:south centre','Reading area:north-west','Garden:south-west'],
        '2020':['Storage:north-east','Desk:centre','Car park:south-east'],
        '2025':['Computer room:north-east(replaces storage)','Desk:east of centre','Study pods:west of centre(new)','Bicycle racks:south-east(replaces car park)']}}
PALETTE=['#235789','#8c3f00','#4d6b29']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'svg.fonttype':'none','svg.hashsalt':'learning-os-en-b4'})
def finish(fig,name):
 fig.savefig(ASSETS/f'task1-{name}.svg',bbox_inches='tight',metadata={'Date':None});plt.close(fig)
def maps(ax,year):
 ax.set(xlim=(0,10),ylim=(-1.7,11));ax.set_aspect('equal');ax.axis('off');ax.set_title(str(year),weight='bold')
 ax.add_patch(Rectangle((.4,.4),9.2,9.2,fc='#faf7ef',ec='#23343e',lw=2))
 def room(x,y,w,h,label,color='#d8e8f2'):
  ax.add_patch(Rectangle((x,y),w,h,fc=color,ec='#23343e'));ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=12)
 room(.9,6,4,3,'Reading area');room(5.4,6,3.7,3,'Storage' if year==2020 else 'Computer\nroom')
 room(.9,1,3.4,2,'Garden','#e1edc8');room(5.7,1,3.4,2,'Car park' if year==2020 else 'Bicycle\nracks','#e9e0d2')
 if year==2020:room(3.8,4,2.4,1.3,'Desk','#f2d5b1')
 else:room(6.5,4,2.4,1.3,'Desk','#f2d5b1');room(.9,4,3.3,1.3,'Study pods','#e5d8ee')
 ax.plot([4.4,5.6],[.4,.4],color='white',lw=4);ax.text(5,-.1,'Entrance',ha='center',va='top',fontsize=12)
 ax.annotate('N',xy=(.1,10.6),xytext=(.1,9.9),ha='center',arrowprops={'arrowstyle':'->'})
 ax.text(5,-1.15,'Road',ha='center');ax.plot([.4,9.6],[-.7,-.7],color='#737373',lw=2)
def main():
 ASSETS.mkdir(parents=True,exist_ok=True);EVIDENCE.mkdir(parents=True,exist_ok=True)
 fig,ax=plt.subplots(figsize=(6,4.8),layout='constrained');d=DATA['line']
 for name,color in zip(['A','B','C'],PALETTE):ax.plot(d['years'],d[name],marker='o',lw=2.5,label=name,color=color)
 ax.set(xticks=d['years'],ylim=(0,100),ylabel='Households with internet access (%)',xlabel='Year',title='Household internet access\nThree fictional countries');ax.grid(axis='y',alpha=.25);ax.legend(title='Country');finish(fig,'line')
 fig,ax=plt.subplots(figsize=(6,4.8),layout='constrained');d=DATA['bar'];xs=list(range(4))
 for shift,year,color in [(-.18,'2020',PALETTE[0]),(.18,'2025',PALETTE[1])]:
  values=d[year];assert sum(values)==100;bars=ax.bar([x+shift for x in xs],values,width=.34,label=year,color=color);ax.bar_label(bars,padding=3)
 ax.set(xticks=xs,xticklabels=d['modes'],ylim=(0,50),ylabel='Journeys (%)',title='Fictional town: journeys by main mode');ax.legend();finish(fig,'bar')
 fig,axs=plt.subplots(2,1,figsize=(5.5,8.4),layout='constrained');d=DATA['pie']
 for ax,year in zip(axs,['2019','2025']):
  assert sum(d[year])==100;wedges,labels,percentages=ax.pie(d[year],labels=d['categories'],autopct='%1.0f%%',colors=PALETTE,textprops={'fontsize':11},wedgeprops={'edgecolor':'white'});[label.set(color='white',weight='bold') for label in percentages];ax.set_title(year,weight='bold')
 fig.suptitle('Fictional submissions: share by format');finish(fig,'pie')
 fig,ax=plt.subplots(figsize=(5.8,3.8),layout='constrained');ax.axis('off');d=DATA['table'];assert sum(d['Before'])==sum(d['After'])==10
 tbl=ax.table(cellText=[[a,b,c] for a,b,c in zip(d['activities'],d['Before'],d['After'])],colLabels=['Activity','Before','After'],loc='center',cellLoc='center');tbl.auto_set_font_size(False);tbl.set_fontsize(12);tbl.scale(1,2)
 ax.set_title('Fictional study group: hours per week (10 total)',pad=20);finish(fig,'table')
 fig,ax=plt.subplots(figsize=(4.8,8),layout='constrained');ax.set(xlim=(0,4),ylim=(0,10.8));ax.axis('off')
 labels=['Collect used paper','Sort paper','Shred paper','Mix with water','Dry and roll']
 for i,label in enumerate(labels):
  y=8.8-i*1.8;ax.add_patch(FancyBboxPatch((.4,y),3.2,.9,boxstyle='round,pad=.06',fc='#d8e8f2',ec='#235789'));ax.text(2,y+.45,label,ha='center',va='center',fontsize=13)
  if i<4:ax.add_patch(FancyArrowPatch((2,y-.1),(2,y-.8),arrowstyle='->',mutation_scale=18))
 ax.set_title('Fictional paper-recycling sequence\nFive stages',fontsize=13);ax.text(2,.3,'Start: used paper\nEnd: dried rolls',ha='center',fontsize=12);finish(fig,'process')
 fig,axs=plt.subplots(2,1,figsize=(5.5,12),layout='constrained');maps(axs[0],2020);maps(axs[1],2025);fig.suptitle('Fictional library site: North up, not to scale');finish(fig,'map')
 (ROOT/'practice/fixtures').mkdir(exist_ok=True);(ROOT/'practice/fixtures/b4-task1-data.json').write_text(json.dumps(DATA,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 result={'engine':'matplotlib','version':matplotlib.__version__,'source_kind':'all data original fictional exercises,not official IELTS tasks','assets':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in ASSETS.glob('task1-*.svg')},'totals_checked':{'bar':[100,100],'pie':[100,100],'table':[10,10]},'process_stages':5,'line_changes_percentage_points':{k:DATA['line'][k][-1]-DATA['line'][k][0] for k in ['A','B','C']}}
 (EVIDENCE/'figure-generation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps({'assets':len(result['assets']),'matplotlib':matplotlib.__version__}))
if __name__=='__main__':main()
