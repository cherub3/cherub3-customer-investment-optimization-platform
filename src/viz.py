"""
Reusable visualization functions.
"""
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd


PALETTE = {
    'blue':   '#2563EB',
    'green':  '#16A34A',
    'red':    '#DC2626',
    'purple': '#7C3AED',
    'amber':  '#D97706',
    'teal':   '#0891B2',
    'slate':  '#94A3B8',
}

SEGMENT_COLORS = {
    'VIP_AT_RISK':         '#EF4444',
    'LOYAL_CORE':          '#16A34A',
    'FUTURE_CHAMPIONS':    '#2563EB',
    'DORMANT_VALUE':       '#D97706',
    'LOW_VALUE_TRANSIENT': '#94A3B8',
}


def apply_style():
    plt.rcParams.update({
        'figure.facecolor': 'white',
        'axes.facecolor':   'white',
        'axes.grid':        True,
        'grid.alpha':       0.3,
        'font.family':      'sans-serif',
        'axes.spines.top':  False,
        'axes.spines.right':False,
    })


def revenue_pareto(sorted_df: pd.DataFrame,
                   revenue_col: str = 'total_revenue',
                   ax=None,
                   title: str = 'Revenue Concentration (Pareto)'):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 5))

    cum_pct_cust = (sorted_df.index + 1) / len(sorted_df) * 100
    cum_pct_rev  = sorted_df[revenue_col].cumsum() / sorted_df[revenue_col].sum() * 100

    ax.plot(cum_pct_cust, cum_pct_rev, color=PALETTE['blue'], linewidth=2.5)
    ax.plot([0, 100], [0, 100], 'k--', alpha=0.3)
    ax.set_xlabel('Cumulative % Customers'); ax.set_ylabel('Cumulative % Revenue')
    ax.set_title(title, fontweight='bold')
    return ax


def kpi_card(ax, value: str, label: str, color: str = '#2563EB'):
    ax.text(0.5, 0.65, value, ha='center', va='center', fontsize=22,
            fontweight='bold', color=color, transform=ax.transAxes)
    ax.text(0.5, 0.25, label, ha='center', va='center', fontsize=10,
            color='#374151', transform=ax.transAxes)
    ax.axis('off')


def segment_bar(seg_series: pd.Series, ax=None, title: str = 'Segment Distribution'):
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 5))
    counts = seg_series.value_counts()
    colors = [SEGMENT_COLORS.get(s, '#94A3B8') for s in counts.index]
    ax.bar(counts.index, counts.values, color=colors, edgecolor='white')
    ax.set_title(title, fontweight='bold')
    ax.tick_params(axis='x', rotation=30)
    return ax
