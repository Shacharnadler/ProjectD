"""Rebuild every report figure and its CPM table from documented inputs.

Run from any directory: python code/generate_figures.py
The schedule durations are planning assumptions, not confirmed calendar dates.
No procurement ranking experiment is executed by this script.
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.font_manager import FontProperties, fontManager
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
INPUTS = json.loads(Path(__file__).with_name('figure_inputs.json').read_text())
FONT = ROOT / 'fonts/LiberationSans-Regular.ttf'
fontManager.addfont(str(FONT))
HEB = FontProperties(fname=str(FONT), size=11)
plt.rcParams.update({'font.family': HEB.get_name(), 'font.size': 11,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'pdf.fonttype': 42})
NAVY, TEAL, RED = '#173652', '#078d91', '#bd4848'

def save(fig, relative, **kw):
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, metadata={'CreationDate': None, 'ModDate': None}, **kw)
    plt.close(fig)

def heb(text):
    # Labels passed here contain Hebrew only; Latin IDs are drawn separately.
    return text[::-1]

def market():
    rows = INPUTS['market']['values']
    fig, ax = plt.subplots(figsize=(7, 3.4))
    x = np.arange(len(rows))
    ax.bar(x, [r['usd_billions'] for r in rows], color=[NAVY, TEAL, '#c5dde0'])
    ax.set_xticks(x, [f"{r['year']}\n{r['status']}" for r in rows])
    ax.set_ylabel('USD billions'); ax.set_ylim(0, 25)
    for i, r in enumerate(rows):
        ax.text(i, r['usd_billions']+.5, str(r['usd_billions']), ha='center', fontweight='bold')
    fig.tight_layout()
    save(fig, 'chapters/04_market_research/figures/market.pdf')
    # Analytic boundary only: neither prices nor vendor performance are invented.
    x = np.linspace(0, 4, 100)
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    ax.fill_between(x, x, 4, color='#e6f2ef', label='Positive first-year net benefit')
    ax.fill_between(x, 0, x, color='#f7e9e7', label='Negative first-year net benefit')
    ax.plot(x, x, color=NAVY, label='Break-even: time saved = cost / exposure')
    ax.set(xlim=(0, 4), ylim=(0, 4),
           xlabel='First-year cost / (meetings x participants x hourly cost)',
           ylabel='Hours saved per participant per meeting')
    ax.set_xticks([]); ax.set_yticks([]); ax.legend(fontsize=8, loc='upper left')
    fig.tight_layout()
    save(fig, 'chapters/04_market_research/figures/cost_performance.pdf')

def data_profile():
    s = INPUTS['data_profile']
    x = sorted(map(int, s['bids_per_item']))
    y = [s['bids_per_item'][str(v)] for v in x]
    assert sum(y) == s['items']
    assert sum(a*b for a,b in zip(x,y)) == s['rows']
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.bar(x, y, color=TEAL); ax.set_xticks(x)
    ax.set_xlabel('Observed bids per committee-item'); ax.set_ylabel('Committee-item groups')
    ax.set_ylim(0, 6500)
    for a, b in zip(x, y): ax.text(a, b+80, f'{b:,}', ha='center', fontsize=9)
    fig.tight_layout()
    save(fig, 'chapters/06_solution_data_method/figures/bids.pdf')

def product_comparison():
    plans=INPUTS['product_comparison']['plans']
    fig,ax=plt.subplots(figsize=(7,3.6))
    for p,col in zip(plans,[NAVY,TEAL,RED]):
        value=100*sum(p['coverage'])/len(p['coverage'])
        ax.scatter(p['annual_usd'],value,s=75,color=col,zorder=3)
        ax.annotate(p['name'],(p['annual_usd'],value),xytext=(0,10),textcoords='offset points',ha='center',fontsize=9,color=col)
    ax.set(xlim=(-900,13900),ylim=(0,115),xlabel='Published annual entry subscription (USD)',ylabel='Documented functional coverage (%)')
    ax.set_xticks([0,3000,6000,9000,12000]);ax.set_yticks([0,20,40,60,80,100])
    ax.grid(True,color='#e1e7e9',linewidth=.6);ax.set_axisbelow(True)
    fig.tight_layout()
    save(fig,'chapters/04_market_research/figures/product_comparison.pdf')

def architecture():
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 7.1); ax.axis('off')
    def box(x, y, w, h, lines):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.07',
                     facecolor='#edf4f6',edgecolor=NAVY,linewidth=1.1))
        ax.text(x+w/2,y+h/2,'\n'.join(heb(t) for t in lines),ha='center',va='center',
                fontproperties=HEB,color=NAVY,linespacing=1.45)
    def arrow(a,b):
        ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=TEAL,lw=1.6,shrinkA=2,shrinkB=3))
    box(2.15,6.05,5.7,.8,['נתונים ותנאי סף','קבוצת השוואה קבועה'])
    box(.55,4.6,4.1,.8,['גרסה עם רכיב סיכון','משקל סיכון משתנה'])
    box(5.35,4.6,4.1,.8,['גרסה ללא רכיב סיכון','אותם קריטריוני בסיס'])
    arrow((3.5,6.03),(2.6,5.43));arrow((6.5,6.03),(7.4,5.43))
    box(1.2,3.05,7.6,.8,['השפעת הסיכון','השוואת דירוגים וזיהוי ספי מעבר'])
    arrow((2.6,4.58),(3.5,3.89));arrow((7.4,4.58),(6.5,3.89))
    box(1.2,1.55,7.6,.8,['יציבות כל גרסה ביחס לדירוג המקורי שלה','הפרעת משקולות, הפרעת נתונים ושילובן'])
    arrow((5,3.03),(5,2.39))
    box(1.2,.15,7.6,.75,['תצוגה לוועדה','דירוגים, פשרות ותחומי יציבות'])
    arrow((5,1.53),(5,.94))
    save(fig,'chapters/06_solution_data_method/figures/architecture.pdf',bbox_inches='tight',pad_inches=.08)

def critical_path(tasks):
    """Topological CPM for a DAG, finish-to-start edges and zero lag."""
    by_id = {t['id']: dict(t) for t in tasks}
    assert len(by_id) == len(tasks), 'Duplicate task IDs'
    pending, order = set(by_id), []
    while pending:
        ready = [t['id'] for t in tasks if t['id'] in pending and
                 all(p in order for p in t['predecessors'])]
        if not ready: raise ValueError('Cycle or unknown predecessor')
        for k in ready:
            t=by_id[k]; assert t['duration']>0
            t['ES']=max((by_id[p]['EF'] for p in t['predecessors']),default=0)
            t['EF']=t['ES']+t['duration'];order.append(k);pending.remove(k)
    end=max(t['EF'] for t in by_id.values())
    for k in reversed(order):
        t=by_id[k]; successors=[v for v in by_id.values() if k in v['predecessors']]
        t['LF']=min((v['LS'] for v in successors),default=end)
        t['LS']=t['LF']-t['duration'];t['TF']=t['LS']-t['ES']
        assert t['TF']>=0 and t['LF']-t['EF']==t['TF']
    return [by_id[t['id']] for t in tasks],end

def gantt():
    tasks,end=critical_path(INPUTS['schedule']['tasks'])
    fig,ax=plt.subplots(figsize=(10.1,6.8))
    for i,t in enumerate(tasks):
        ax.barh(i,t['duration'],left=t['ES'],height=.55,
                color=RED if t['TF']==0 else TEAL)
        if t['TF']:
            ax.barh(i,t['TF'],left=t['EF'],height=.55,facecolor='#ecf0f2',
                    edgecolor='#a2afb9',hatch='////',linewidth=.5)
        ax.text(t['ES']+t['duration']/2,i,t['id'],ha='center',va='center',color='white',fontweight='bold')
        if t['id'] in ('A','D','E','J','K'):
            ax.plot(t['EF'],i,'D',color=NAVY,markersize=5,clip_on=False)
    ax.set_yticks(range(len(tasks)),[heb(t['label']) for t in tasks],fontproperties=HEB)
    ax.invert_yaxis();ax.yaxis.tick_right();ax.tick_params(axis='y',length=0,pad=12)
    ax.set_xticks(range(end+1));ax.set_xlim(0,end+.4)
    ax.set_xlabel(heb('שבועות מתחילת הפרויקט'),fontproperties=HEB,labelpad=9)
    ax.xaxis.grid(True,color='#dfe5e8',linewidth=.6);ax.set_axisbelow(True)
    handles=[Patch(facecolor=RED,label=heb('נתיב קריטי')),
             Patch(facecolor=TEAL,label=heb('משימה עם מרווח')),
             Patch(facecolor='#ecf0f2',edgecolor='#a2afb9',hatch='////',label=heb('מרווח כולל'))]
    ax.legend(handles=handles,loc='upper left',bbox_to_anchor=(0,1.11),ncol=3,
              prop=FontProperties(fname=str(FONT),size=10),frameon=False)
    fig.subplots_adjust(left=.04,right=.70,top=.88,bottom=.13)
    save(fig,'chapters/07_work_plan/figures/gantt.pdf',bbox_inches='tight',pad_inches=.12)
    rows=[r'\begin{table}[H]\centering\small',
          r'\caption{משכים מתוכננים וחישוב הנתיב הקריטי בשבועות}\label{tab:cpm}',
          r'\begin{tabular}{crrrrrr}',
          r'\toprule קוד & משך & $ES$ & $EF$ & $LS$ & $LF$ & $TF$ \\\midrule']
    for t in tasks:
        rows.append(' & '.join(str(t[k]) for k in ('id','duration','ES','EF','LS','LF','TF'))+r'\\')
    rows += [r'\bottomrule\end{tabular}',r'\end{table}']
    (ROOT/'chapters/07_work_plan/cpm_table.tex').write_text('\n'.join(rows)+'\n')
    print('CPM duration:',end,'; critical tasks:',','.join(t['id'] for t in tasks if t['TF']==0))

if __name__=='__main__':
    market();product_comparison();data_profile();architecture();gantt()
    print('Rebuilt six figures and one CPM table.')
