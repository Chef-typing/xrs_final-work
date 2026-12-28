"""Figures for the visual edition. All tables are existing checked CSVs."""
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter
from fontTools.ttLib import TTFont
import numpy as np
import pandas as pd
from PIL import Image, ImageOps

edition = Path(__file__).resolve().parent
data_dir = edition.parent / '02_Data'
maps = edition.parent / '04_Figures'
figures = edition / 'figures'
alternatives = edition / 'alternatives'
for directory in (figures, alternatives):
    directory.mkdir(exist_ok=True)

font_dir = tempfile.TemporaryDirectory()
font_path = Path(font_dir.name) / 'NotoSansSC.otf'
with TTFont('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', fontNumber=2) as font:
    font.save(font_path)
font_manager.fontManager.addfont(font_path)
paper, ink, note, grid = '#FFFFFF', '#213331', '#506663', '#DEE7E4'
teal, ochre, neutral = '#01665E', '#8C510A', '#707D78'
light_teal, light_ochre = '#80CDC1', '#DFC27D'
cover_colors = ['#F4E7CD', '#D8C69B', '#A7B8A6', '#588D80', '#155B54']
plt.rcParams.update({
    'font.family': 'Noto Sans CJK SC', 'font.size': 10,
    'figure.facecolor': paper, 'axes.facecolor': paper,
    'axes.labelcolor': ink, 'axes.edgecolor': grid, 'axes.spines.top': False,
    'axes.spines.right': False, 'text.color': ink, 'xtick.color': note,
    'ytick.color': note, 'axes.unicode_minus': False,
    'savefig.facecolor': paper, 'pdf.fonttype': 42,
})

coverage = pd.read_csv(data_dir / '覆盖度结构_统计期未标明.csv')
trends = pd.read_csv(data_dir / '趋势分级与面积核对.csv')
trend_pct = trends['原趋势表面积_km2占比_pct'].to_numpy()
series = {metric: pd.read_csv(data_dir / f'{metric}年度序列_图读近似.csv')
          for metric in ['NDVI', 'FVC']}
fits = pd.read_csv(data_dir / '年度拟合与分段_图读近似.csv').set_index('指标')
years = series['NDVI']['年份'].to_numpy()

def save(fig, name, folder=figures):
    fig.savefig(folder / f'{name}.png', dpi=325)
    plt.close(fig)

def panel(ax, title, right=None):
    ax.set_title(title, loc='left', fontsize=12, fontweight='bold', pad=9)
    if right:
        ax.set_title(right, loc='right', fontsize=8.7, color=note, pad=9)

def map_panel(ax, filename):
    with Image.open(maps / filename) as source:
        ax.imshow(source)
    ax.set_axis_off()

def cover_strip():
    fig, ax = plt.subplots(figsize=(8.6, 1.85), layout='constrained')
    spans = coverage['重算占比_pct'].to_numpy()
    start = np.r_[0, np.cumsum(spans[:-1])]
    for i, (left, width, color) in enumerate(zip(start, spans, cover_colors)):
        ax.barh(.76, width, height=.33, left=left, color=color, edgecolor='white', linewidth=1)
        if i >= 3:
            ax.text(left + width / 2, .76, f'{width:.2f}%', color='white',
                    fontsize=13, fontweight='bold', ha='center', va='center')
    names = ['低', '中低', '中', '中高', '高']
    limits = ['<30%', '30–<45%', '45–<60%', '60–<75%', '≥75%']
    for i, (color, name, limit, span) in enumerate(zip(cover_colors, names, limits, spans)):
        x = 10 + 20 * i
        ax.scatter(x, .37, s=48, c=color, edgecolor=ink, linewidth=.3)
        ax.text(x, .22, f'{name}｜{span:.2f}%', ha='center', va='center', fontsize=10)
        ax.text(x, .065, limit, ha='center', va='center', fontsize=9, color=note)
    ax.set(xlim=(0, 100), ylim=(0, 1))
    ax.set_axis_off()
    save(fig, '02-fvc-composition')

def annual_chart():
    fig = plt.figure(figsize=(8.65, 5.0), layout='constrained')
    layout = fig.add_gridspec(2, 2, width_ratios=[4.15, 1.3])
    for i, (metric, color, tint) in enumerate([('NDVI', teal, '#EBF5F1'), ('FVC', ochre, '#F8F1E5')]):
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
    save(fig, '03-annual-trends')

def diverging_trends():
    fig = plt.figure(figsize=(8.6, 3.25), layout='constrained')
    slots = fig.add_gridspec(2, 1, height_ratios=[1, 3])
    strip = fig.add_subplot(slots[0, 0])
    strip.set_axis_off()
    strip.plot([.025,.975],[.25,.25], transform=strip.transAxes, color=grid)
    groups = [('退化', sum(trend_pct[:3]), ochre), ('基本不变', trend_pct[3], neutral),
              ('改善', sum(trend_pct[4:]), teal)]
    for x, (label, value, color) in zip([.17,.5,.83], groups):
        strip.text(x, .87, label, transform=strip.transAxes, ha='center', color=color, fontsize=10)
        strip.text(x, .34, f'{value:.2f}%', transform=strip.transAxes, ha='center',
                   color=color, fontsize=17, fontweight='bold')
    ax = fig.add_subplot(slots[1, 0])
    levels = np.arange(3)
    negatives, positives = trend_pct[2::-1], trend_pct[4:]
    ax.axvspan(-74, 0, color='#FAF5EC', zorder=0)
    ax.axvspan(0, 74, color='#F0F7F5', zorder=0)
    ax.barh(levels, -negatives, height=.46, color=['#C08F43','#A96D22',ochre], zorder=3)
    ax.barh(levels, positives, height=.46, color=['#4A9B8F','#257D72',teal], zorder=3)
    for i, (neg, pos) in enumerate(zip(negatives, positives)):
        ax.text(-neg-1, i, f'{neg:.2f}%', ha='right', va='center', color=ochre, fontsize=9)
        ax.text(pos+1, i, f'{pos:.2f}%', ha='left', va='center', color=teal, fontsize=9)
    ax.axvline(0, color=neutral, lw=.85)
    ax.set(xlim=(-74, 76), yticks=levels, yticklabels=['轻度','中度','明显'],
           xticks=np.arange(-60, 61, 20), xlabel='面积占比（%）')
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{abs(x):g}'))
    ax.tick_params(axis='y', length=0)
    ax.grid(axis='x', lw=.6, color=grid)
    ax.text(-35, 2.55, '← 退化方向', ha='center', color=ochre, fontsize=9)
    ax.text(35, 2.55, '改善方向 →', ha='center', color=teal, fontsize=9)
    ax.set_ylim(2.86, -.48)
    save(fig, '04-diverging-trends')

def anomaly_tiles():
    fig, ax = plt.subplots(figsize=(8.65, 2.75), layout='constrained')
    arr = np.array([(series[m]['图读值'] - series[m]['图读值'].mean()) * 1000 for m in ['NDVI','FVC']])
    norm = TwoSlopeNorm(vcenter=0, vmin=-50, vmax=50)
    cmap = LinearSegmentedColormap.from_list('muted_brbg', [ochre, '#FCFAF3', teal])
    mesh = ax.pcolormesh(np.arange(24), np.arange(3), arr, norm=norm, cmap=cmap,
                         linewidth=.6, edgecolors=paper)
    ax.set(yticks=[.5,1.5], yticklabels=['NDVI','FVC'], xticks=np.arange(23)+.5,
           xticklabels=[f'{y%100:02d}' for y in years], xlabel='年份（2000—2022）')
    ax.invert_yaxis()
    ax.tick_params(length=0)
    for i, row in enumerate(arr):
        for j, value in enumerate(row):
            ax.text(j+.5, i+.5, f'{value:+.0f}', ha='center', va='center',
                    fontsize=7.3, color=paper if abs(value) > 23 else ink)
    panel(ax, '备选 A｜年度距平热图', '各值减去所在指标的23年均值')
    cbar = fig.colorbar(mesh, ax=ax, orientation='horizontal', shrink=.51, pad=.16, aspect=32)
    cbar.set_label('年度距平（以 0.001 为单位）', fontsize=9)
    save(fig, 'A-annual-anomaly-heatmap', alternatives)

def period_slope():
    fig, ax = plt.subplots(figsize=(8.65, 3.35), layout='constrained')
    panel(ax, '备选 B｜分段均值坡度图', '统一纵轴 · 原散点图近似读数')
    ycols = ['2000—2010均值', '2011—2022均值']
    for metric, color in [('NDVI', teal), ('FVC', ochre)]:
        a, b = fits.loc[metric, ycols].to_numpy(dtype=float)
        ax.plot([0,1], [a,b], '-o', lw=3, ms=7, color=color)
        ax.text(-.022,a,f'{metric}  {a:.3f}',va='center',ha='right',color=color,fontsize=11)
        ax.text(1.022,b,f'{b:.3f}',va='center',color=color,fontsize=11)
        ax.annotate(f'{b-a:+.3f}', (.52,(a+b)/2), xytext=(0,9), textcoords='offset points',
                    color=color,ha='center',fontsize=10)
    ax.set(xlim=(-.29,1.26),ylim=(.692,.755),xticks=[0,1],xticklabels=['2000—2010','2011—2022'],
           ylabel='分段均值')
    ax.grid(axis='y',color=grid,linewidth=.7)
    ax.set_axisbelow(True)
    save(fig, 'B-period-slopegraph', alternatives)

def coverage_dots():
    fig, ax = plt.subplots(figsize=(8.65, 3.5), layout='constrained')
    panel(ax, '备选 C｜覆盖等级面积点图', '表内面积合计 11 804.57 km²')
    y = np.arange(len(coverage))
    widths = coverage['重算占比_pct']
    ax.hlines(y,0,widths,color=cover_colors,linewidth=4)
    ax.scatter(widths,y,color=cover_colors,edgecolors=ink,linewidth=.4,s=75,zorder=3)
    for i, (pct, area) in enumerate(zip(widths,coverage['原表面积_km2'])):
        ax.text(pct+1.25,i,f'{pct:.2f}%  ·  {area:,.2f} km²',va='center',fontsize=9.5)
    ax.set(xlim=(0,65),yticks=y,yticklabels=coverage['类别'],xlabel='覆盖等级面积占比（%）')
    ax.invert_yaxis()
    ax.grid(axis='x',color=grid,linewidth=.65)
    ax.tick_params(axis='y',length=0)
    save(fig, 'C-fvc-area-dotplot', alternatives)

def trend_rank():
    fig, ax = plt.subplots(figsize=(8.65, 3.7), layout='constrained')
    panel(ax, '备选 D｜七级趋势面积排序', '按所占面积排序')
    order = trend_pct.argsort()[::-1]
    names = trends['类别'].to_numpy()[order]
    palette = [ochre] * 3 + [neutral] + [teal] * 3
    y = np.arange(7)
    ax.barh(y, trend_pct[order], height=.57, color=[palette[i] for i in order])
    for yi, value in zip(y, trend_pct[order]):
        ax.text(value+.8,yi,f'{value:.2f}%',va='center',fontsize=9)
    ax.set(xlim=(0,76),yticks=y,yticklabels=names,xlabel='分类面积占比（%）')
    ax.invert_yaxis()
    ax.grid(axis='x',color=grid,linewidth=.65)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y',length=0)
    save(fig, 'D-trend-rank', alternatives)

fig, axes = plt.subplots(2, 2, figsize=(8.65, 4.85), layout='constrained')
for ax, title, asset in zip(axes.flat, ['(a) 长沙市区位','(b) 2000年','(c) 2011年','(d) 2022年'],
                            ['研究区位置.jpg','FVC_2000.jpg','FVC_2011.jpg','FVC_2022.jpg']):
    panel(ax, title)
    map_panel(ax, asset)
save(fig, '01-fvc-map-atlas')
cover_strip()
annual_chart()
diverging_trends()
fig, ax = plt.subplots(figsize=(8.65, 4.15), layout='constrained')
map_panel(ax, '原趋势空间图.jpg')
save(fig, '05-trend-map')

anomaly_tiles()
period_slope()
coverage_dots()
trend_rank()
gallery = Image.new('RGB', (1750, 880), '#DEE7E4')
for i, path in enumerate(sorted(alternatives.glob('[A-D]-*.png'))):
    with Image.open(path) as source:
        panel_image = ImageOps.contain(source, (852, 426))
        x = (i % 2) * 875 + (875 - panel_image.width) // 2
        y = (i // 2) * 440 + (440 - panel_image.height) // 2
        gallery.paste(panel_image, (x, y))
gallery.save(alternatives / '00-options-overview.png')
