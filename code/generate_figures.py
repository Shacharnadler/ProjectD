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
from matplotlib.patches import FancyBboxPatch
from matplotlib.font_manager import FontProperties, fontManager
import numpy as np
from PIL import Image, ImageDraw, ImageFont, features
from bidi.algorithm import get_display
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

ROOT = Path(__file__).resolve().parents[1]
INPUTS = json.loads(Path(__file__).with_name('figure_inputs.json').read_text(encoding='utf-8'))
FONT = ROOT / 'fonts/LiberationSans-Regular.ttf'
fontManager.addfont(str(FONT))
HEB = FontProperties(fname=str(FONT), size=11)
plt.rcParams.update({
    'font.family': HEB.get_name(),
    'font.size': 11,
    'axes.spines.top': False,
    'axes.spines.right': False,
    'pdf.fonttype': 42,
})
NAVY, TEAL, RED = '#173652', '#078d91', '#bd4848'


def save(fig, relative, **kw):
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, metadata={'CreationDate': None, 'ModDate': None}, **kw)
    plt.close(fig)


def heb(text):
    """Convert logical RTL text into visual order for Matplotlib text objects."""
    return get_display(str(text), base_dir='R')


def rtl_image(text, size=17, color='#222222'):
    """Render Hebrew correctly: RAQM when available; python-bidi otherwise."""
    raqm = features.check('raqm')
    if raqm:
        font = ImageFont.truetype(str(FONT), size=size,
                                  layout_engine=ImageFont.Layout.RAQM)
        visual_text = str(text)
        kwargs = {'direction': 'rtl'}
    else:
        font = ImageFont.truetype(str(FONT), size=size,
                                  layout_engine=ImageFont.Layout.BASIC)
        visual_text = get_display(str(text), base_dir='R')
        kwargs = {}

    scratch = Image.new('RGBA', (2, 2), (255, 255, 255, 0))
    painter = ImageDraw.Draw(scratch)
    bounds = painter.textbbox((0, 0), visual_text, font=font, **kwargs)
    w, h = bounds[2] - bounds[0], bounds[3] - bounds[1]

    output = Image.new('RGBA', (w + 8, h + 8), (255, 255, 255, 0))
    painter = ImageDraw.Draw(output)
    painter.text((4 - bounds[0], 4 - bounds[1]), visual_text,
                 font=font, fill=color, **kwargs)
    return np.asarray(output)


def rtl_at(ax, x, y, text, *, size=17, xycoords='data',
           align=(0, .5), offset=(0, 0)):
    box = AnnotationBbox(
        OffsetImage(rtl_image(text, size=size), zoom=1),
        (x, y), xycoords=xycoords, xybox=offset,
        boxcoords='offset points', box_alignment=align,
        frameon=False, pad=0,
    )
    ax.add_artist(box)
    return box


def market():
    rows = INPUTS['market']['values']
    fig, ax = plt.subplots(figsize=(7, 3.4))
    x = np.arange(len(rows))
    ax.bar(x, [r['usd_billions'] for r in rows], color=[NAVY, TEAL, '#c5dde0'])
    ax.set_xticks(x, [f"{r['year']}\n{r['status']}" for r in rows])
    ax.set_ylabel('USD billions')
    ax.set_ylim(0, 25)
    for i, r in enumerate(rows):
        ax.text(i, r['usd_billions'] + .5, str(r['usd_billions']),
                ha='center', fontweight='bold')
    fig.tight_layout()
    save(fig, 'chapters/04_market_research/figures/market.pdf')

    x = np.linspace(0, 4, 100)
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    ax.fill_between(x, x, 4, color='#e6f2ef', label='Positive first-year net benefit')
    ax.fill_between(x, 0, x, color='#f7e9e7', label='Negative first-year net benefit')
    ax.plot(x, x, color=NAVY, label='Break-even: time saved = cost / exposure')
    ax.set(
        xlim=(0, 4), ylim=(0, 4),
        xlabel='First-year cost / (meetings x participants x hourly cost)',
        ylabel='Hours saved per participant per meeting',
    )
    ax.set_xticks([])
    ax.set_yticks([])
    ax.legend(fontsize=8, loc='upper left')
    fig.tight_layout()
    save(fig, 'chapters/04_market_research/figures/cost_performance.pdf')


def data_profile():
    s = INPUTS['data_profile']
    x = sorted(map(int, s['bids_per_item']))
    y = [s['bids_per_item'][str(v)] for v in x]
    assert sum(y) == s['items']
    assert sum(a * b for a, b in zip(x, y)) == s['rows']
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.bar(x, y, color=TEAL)
    ax.set_xticks(x)
    ax.set_xlabel('Observed bids per committee-item')
    ax.set_ylabel('Committee-item groups')
    ax.set_ylim(0, 6500)
    for a, b in zip(x, y):
        ax.text(a, b + 80, f'{b:,}', ha='center', fontsize=9)
    fig.tight_layout()
    save(fig, 'chapters/06_solution_data_method/figures/bids.pdf')


def architecture():
    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.1)
    ax.axis('off')

    def box(x, y, w, h, lines):
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle='round,pad=0.07',
            facecolor='#edf4f6', edgecolor=NAVY, linewidth=1.1,
        ))
        for idx, line in enumerate(lines):
            # slight vertical distribution for multiline Hebrew, using image rendering
            y_pos = y + h / 2 + (len(lines) - 1) * 0.34 / 2 - idx * 0.34
            rtl_at(ax, x + w / 2, y_pos, line, size=12, align=(.5, .5))

    def arrow(a, b):
        ax.annotate('', xy=b, xytext=a,
                    arrowprops=dict(arrowstyle='->', color=TEAL, lw=1.6,
                                    shrinkA=2, shrinkB=3))

    box(2.15, 6.05, 5.7, .8, ['נתונים ותנאי סף', 'קבוצת השוואה קבועה'])
    box(.55, 4.6, 4.1, .8, ['גרסה עם רכיב סיכון', 'משקל סיכון משתנה'])
    box(5.35, 4.6, 4.1, .8, ['גרסה ללא רכיב סיכון', 'אותם קריטריוני בסיס'])
    arrow((3.5, 6.03), (2.6, 5.43))
    arrow((6.5, 6.03), (7.4, 5.43))
    box(1.2, 3.05, 7.6, .8, ['השפעת הסיכון', 'השוואת דירוגים וזיהוי ספי מעבר'])
    arrow((2.6, 4.58), (3.5, 3.89))
    arrow((7.4, 4.58), (6.5, 3.89))
    box(1.2, 1.55, 7.6, .8, ['יציבות כל גרסה ביחס לדירוג המקורי שלה', 'הפרעת משקולות, הפרעת נתונים ושילובן'])
    arrow((5, 3.03), (5, 2.39))
    box(1.2, .15, 7.6, .75, ['תצוגה לוועדה', 'דירוגים, פשרות ותחומי יציבות'])
    arrow((5, 1.53), (5, .94))
    save(fig, 'chapters/06_solution_data_method/figures/architecture.pdf',
         bbox_inches='tight', pad_inches=.08)


def critical_path(tasks):
    """Topological CPM for a DAG, finish-to-start edges and zero lag."""
    by_id = {t['id']: dict(t) for t in tasks}
    assert len(by_id) == len(tasks), 'Duplicate task IDs'
    pending, order = set(by_id), []
    while pending:
        ready = [t['id'] for t in tasks if t['id'] in pending and
                 all(p in order for p in t['predecessors'])]
        if not ready:
            raise ValueError('Cycle or unknown predecessor')
        for k in ready:
            t = by_id[k]
            assert t['duration'] > 0
            t['ES'] = max((by_id[p]['EF'] for p in t['predecessors']), default=0)
            t['EF'] = t['ES'] + t['duration']
            order.append(k)
            pending.remove(k)
    end = max(t['EF'] for t in by_id.values())
    for k in reversed(order):
        t = by_id[k]
        successors = [v for v in by_id.values() if k in v['predecessors']]
        t['LF'] = min((v['LS'] for v in successors), default=end)
        t['LS'] = t['LF'] - t['duration']
        t['TF'] = t['LS'] - t['ES']
        assert t['TF'] >= 0 and t['LF'] - t['EF'] == t['TF']
    return [by_id[t['id']] for t in tasks], end


def gantt():
    tasks, end = critical_path(INPUTS['schedule']['tasks'])
    fig, ax = plt.subplots(figsize=(10.1, 6.8))
    for i, t in enumerate(tasks):
        ax.barh(i, t['duration'], left=t['ES'], height=.55,
                color=RED if t['TF'] == 0 else TEAL)
        if t['TF']:
            ax.barh(i, t['TF'], left=t['EF'], height=.55,
                    facecolor='#ecf0f2', edgecolor='#a2afb9',
                    hatch='////', linewidth=.5)
        ax.text(t['ES'] + t['duration'] / 2, i, t['id'],
                ha='center', va='center', color='white', fontweight='bold')
        if t['id'] in ('A', 'D', 'E', 'J', 'K'):
            ax.plot(t['EF'], i, 'D', color=NAVY, markersize=5, clip_on=False)

    ax.set_yticks(range(len(tasks)))
    ax.set_yticklabels([])
    ax.invert_yaxis()
    ax.yaxis.tick_right()
    ax.tick_params(axis='y', length=0)

    for i, task in enumerate(tasks):
        rtl_at(ax, 1.0, i, task['label'], size=16,
               xycoords=ax.get_yaxis_transform(), offset=(10, 0))

    tick_steps = (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000)
    step = next((s for s in tick_steps if end / s <= 25),
                10 ** (len(str(int(end))) - 1))
    ticks = list(range(0, int(end) + 1, step))
    if end - ticks[-1] >= step / 2:
        ticks.append(end)
    ax.set_xticks(ticks)
    ax.set_xlim(0, end + max(.4, step * .05))
    rtl_at(ax, .5, -.105, 'שבועות מתחילת הפרויקט', size=17,
           xycoords='axes fraction', align=(.5, .5))
    ax.xaxis.grid(True, color='#dfe5e8', linewidth=.6)
    ax.set_axisbelow(True)

    for xfrac, label, col, hatched in (
        (.02, 'נתיב קריטי', RED, False),
        (.30, 'משימה עם מרווח', TEAL, False),
        (.69, 'מרווח כולל', '#ecf0f2', True),
    ):
        ax.add_patch(plt.Rectangle(
            (xfrac, 1.075), .06, .023,
            transform=ax.transAxes,
            facecolor=col,
            edgecolor='#a2afb9' if hatched else col,
            hatch='////' if hatched else None,
            clip_on=False,
        ))
        rtl_at(ax, xfrac + .068, 1.086, label, size=14,
               xycoords='axes fraction')

    fig.subplots_adjust(left=.04, right=.70, top=.88, bottom=.13)
    save(fig, 'chapters/07_work_plan/figures/gantt.pdf',
         bbox_inches='tight', pad_inches=.12)

    rows = [
        r'\begin{table}[H]\centering\small',
        r'\caption{משכים מתוכננים וחישוב הנתיב הקריטי בשבועות}\label{tab:cpm}',
        r'\begin{tabular}{crrrrrr}',
        r'\toprule קוד & משך & $ES$ & $EF$ & $LS$ & $LF$ & $TF$ \\\midrule',
    ]
    for t in tasks:
        rows.append(' & '.join(str(t[k]) for k in ('id', 'duration', 'ES', 'EF', 'LS', 'LF', 'TF')) + r'\\')
    rows += [r'\bottomrule\end{tabular}', r'\end{table}']
    (ROOT / 'chapters/07_work_plan/cpm_table.tex').write_text('\n'.join(rows) + '\n', encoding='utf-8')
    print('CPM duration:', end, '; critical tasks:', ','.join(t['id'] for t in tasks if t['TF'] == 0))


if __name__ == '__main__':
    market()
    data_profile()
    architecture()
    gantt()
    print('Rebuilt five figures and one CPM table.')
