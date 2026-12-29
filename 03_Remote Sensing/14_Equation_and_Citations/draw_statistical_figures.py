"""Figures for the visual edition. All tables are existing checked CSVs."""
import tempfile
from pathlib import Path
from matplotlib.text import Text

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from fontTools.ttLib import TTFont
import numpy as np
import pandas as pd

edition = Path(__file__).resolve().parent
data_dir = edition.parent / '02_Data'
figures = edition / 'figures'
figures.mkdir(exist_ok=True)

font_dir = tempfile.TemporaryDirectory()
font_path = Path(font_dir.name) / 'NotoSansSC.otf'
with TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', fontNumber=2) as font:
    font.save(font_path)
font_manager.fontManager.addfont(font_path)
paper, ink, note, grid = '#FFFFFF', '#25364B', '#50647D', '#DFE8F1'
blue, orange, neutral = '#497AB7', '#F27144', '#E2B94A'
sky, pink = '#7EB6D5', '#DD7389'
plt.rcParams.update({
    'font.family': 'Noto Sans CJK SC', 'font.size': 10,
    'figure.facecolor': paper, 'axes.facecolor': paper,
    'axes.labelcolor': ink, 'axes.edgecolor': grid, 'axes.spines.top': False,
    'axes.spines.right': False, 'text.color': ink, 'xtick.color': note,
    'ytick.color': note, 'axes.unicode_minus': False,
    'savefig.facecolor': paper, 'pdf.fonttype': 42,
})

series = {metric: pd.read_csv(data_dir / f'{metric}年度序列_图读近似.csv')
          for metric in ['NDVI', 'FVC']}
fits = pd.read_csv(data_dir / '年度拟合与分段_图读近似.csv').set_index('指标')
years = series['NDVI']['年份'].to_numpy()

def save(fig, name, folder=figures):
    for label in fig.findobj(match=Text):
        label.set_color('black')
    fig.savefig(folder / f'{name}.png', dpi=325)
    plt.close(fig)

def panel(ax, title, right=None):
    ax.set_title(title, loc='left', fontsize=12, fontweight='bold', pad=9)
    if right:
        ax.set_title(right, loc='right', fontsize=8.7, color=note, pad=9)

def annual_chart():
    fig = plt.figure(figsize=(8.65, 4.5), layout='constrained')
    layout = fig.add_gridspec(2, 2, width_ratios=[4.15, 1.3])
    for i, (metric, color, tint) in enumerate([('NDVI', blue, '#EAF5FC'), ('FVC', pink, '#FCECF1')]):
        ax = fig.add_subplot(layout[i, 0])
        side = fig.add_subplot(layout[i, 1], sharey=ax)
        y = series[metric]['图读值'].to_numpy()
        fit = fits.loc[metric]
        panel(ax, f'({chr(97+i)}) {metric}', f"斜率 {fit['线性斜率每年']:+.4f}/年 · R² {fit.R2:.2f}")
        ax.axvspan(2010.5, 2022.55, color=tint)
        ax.plot(years, y, '-o', color=color, lw=1.65, ms=4, mfc=paper, mew=1.1, zorder=4)
        ax.plot(years, series[metric]['线性拟合'], '--', color=note, lw=1.1, zorder=3)
        for index, dy, va in [(y.argmin(), -8, 'top'), (y.argmax(), 8, 'bottom')]:
            ax.annotate(f'{years[index]} · {y[index]:.3f}', (years[index], y[index]),
                        xytext=(0, dy), textcoords='offset points', ha='center',
                        va=va, color=color, fontsize=8.5)
        ax.set(xlim=(1999.3, 2022.7), ylim=(y.min()-.018, y.max()+.017),
               xticks=[2000, 2005, 2010, 2015, 2020, 2022], ylabel='指标值')
        ax.tick_params(axis='x', labelbottom=(i == 1))
        ax.grid(axis='y', color=grid, lw=.65)
        ax.set_axisbelow(True)
        means = [fit['2000—2010均值'], fit['2011—2022均值']]
        panel(side, '分段均值')
        side.plot([0, 1], means, color=color, lw=1.35, zorder=2)
        side.scatter([0, 1], means, c=[paper, color], edgecolors=color, s=35, zorder=4)
        for x, value in enumerate(means):
            side.annotate(f'{value:.3f}', (x, value), xytext=(0, 9), textcoords='offset points',
                          ha='center', fontsize=9, color=color)
        side.set(xlim=(-.42, 1.42), xticks=[0, 1], xticklabels=['前段', '后段'])
        side.tick_params(axis='both', length=0, labelleft=False)
        side.spines[['left', 'bottom']].set_visible(False)
        side.grid(axis='y', color=grid, lw=.65)
        if i == 1:
            ax.set_xlabel('年份')
    save(fig, '02-annual-trends')

def anomaly_tiles(name, folder, standalone=False):
    fig, ax = plt.subplots(figsize=(8.65, 2.55 if standalone else 2.15), layout='constrained')
    arr = np.array([(series[m]['图读值'] - series[m]['图读值'].mean()) * 1000 for m in ['NDVI','FVC']])
    norm = TwoSlopeNorm(vcenter=0, vmin=-45, vmax=45)
    cmap = LinearSegmentedColormap.from_list('blue_orange',
        [blue, sky, '#BDE2ED', '#F0FAD9', '#FEEAA1', '#FCB567', orange])
    mesh = ax.pcolormesh(np.arange(24), np.arange(3), arr, norm=norm, cmap=cmap,
                         linewidth=.6, edgecolors=paper)
    ax.set(yticks=[.5,1.5], yticklabels=['NDVI','FVC'], xticks=np.arange(23)+.5,
           xticklabels=[f'{y%100:02d}' for y in years], xlabel='年份（2000—2022）')
    ax.invert_yaxis()
    ax.tick_params(length=0)
    for i, row in enumerate(arr):
        for j, value in enumerate(row):
            ax.text(j+.5, i+.5, f'{value:+.0f}', ha='center', va='center',
                    fontsize=7.3, color=paper if value < -32 else ink)
    if standalone:
        panel(ax, 'A｜年度距平热图', '各值减去所在指标的23年均值')
    cbar = fig.colorbar(mesh, ax=ax, orientation='horizontal', shrink=.51, pad=.16, aspect=32)
    cbar.set_label('年度距平（以 0.001 为单位）', fontsize=9)
    cbar.set_ticks([-40, -20, 0, 20, 40])
    save(fig, name, folder)

annual_chart()
anomaly_tiles('03-annual-anomaly-heatmap', figures)
