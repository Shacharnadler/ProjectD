"""Reproduce the public-pricing chart in chapter 4.
Source: https://marketdojo.com/sourcing/ (monthly GBP prices retrieved 2026-11-22).
This is a price chart, not a software performance benchmark.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

monthly_gbp = {'Simple': 1000, 'Pro': 1500, 'Strategic': 2000}
annual_nominal = [12 * n for n in monthly_gbp.values()]
fig, ax = plt.subplots(figsize=(7.6, 3.1))
bars = ax.barh(list(monthly_gbp), annual_nominal)
ax.invert_yaxis()
ax.set_xlabel('GBP per user / 12 months at monthly rate (not annual contract quote)')
ax.set_xlim(0, 27000)
for bar, val in zip(bars, annual_nominal):
    ax.text(val + 300, bar.get_y()+bar.get_height()/2, f'GBP {val:,}', va='center', fontsize=9)
fig.tight_layout()
out=Path(__file__).resolve().parent.parent/'chapters/04_market_research/figures/marketdojo_price_benchmark.pdf'
fig.savefig(out, bbox_inches='tight')
print(out)
