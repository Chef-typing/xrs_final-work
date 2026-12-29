"""Recompose the annual map plate and redraw the trend chart."""
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter
from fontTools.ttLib import TTFont
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

edition = Path(__file__).resolve().parent
source = Path(sys.argv[1])
out = edition / 'figures'
out.mkdir(exist_ok=True)
typeface = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
label = ImageFont.truetype(typeface, 38, index=2)
detail = ImageFont.truetype(typeface, 31, index=2)
plate = Image.new('RGB', (2700, 1990), 'white')
draw = ImageDraw.Draw(plate)
periods = [(2000, '起始年'), (2011, 'FVC低值'), (2013, 'NDVI低值'),
           (2020, 'NDVI最高'), (2022, '末年')]
for i, (year, note) in enumerate(periods):
    x, y = (i % 2) * 1350, (i // 2) * 663
    draw.text((x+25, y+8), f'({chr(97+i)}) {year}年 · {note}', font=label, fill='#000000')
    with Image.open(source / f'{year}.jpg') as original:
        tile = ImageOps.contain(original.convert('RGB'), (1310, 586))
    plate.paste(tile, (x + (1350-tile.width)//2, y+62))
# Sample swatches from the printed legend, preserving the supplied class colors.
with Image.open(source / '2000.jpg') as original:
    for i, (y, legend) in enumerate(zip([214, 227, 240, 253, 266],
            ['低覆盖  <30%', '中低覆盖  30%–<45%', '中覆盖  45%–<60%',
             '中高覆盖  60%–<75%', '高覆盖  ≥75%'])):
        x0, y0 = round(562*original.width/680), round(y*original.height/298)
        rgb = ImageOps.contain(original.crop((x0-4,y0-4,x0+5,y0+5)).convert('RGB'), (1, 1)).getpixel((0, 0))
        line = 1500 + i * 67
        draw.rectangle((1460,line,1514,line+36), fill=rgb)
        draw.text((1534,line-5), legend, font=detail, fill='#000000')
draw.text((1460,1412), '各年份植被覆盖度分级', font=label, fill='#000000')
plate.save(out / '02-fvc-map-plate.jpg', quality=93, dpi=(360, 360))

font_cache = tempfile.TemporaryDirectory()
font_path = Path(font_cache.name) / 'noto-sc.otf'
with TTFont(typeface, fontNumber=2) as font:
    font.save(font_path)
font_manager.fontManager.addfont(font_path)
plt.rcParams.update({
    'font.family':'Noto Sans CJK SC', 'text.color':'#000000', 'axes.labelcolor':'#000000', 'xtick.color':'#000000', 'ytick.color':'#000000',
    'axes.spines.top':False, 'axes.spines.right':False,
    'axes.spines.left':False, 'axes.edgecolor':'#AAAAAA',
    'axes.unicode_minus':False, 'svg.fonttype':'path',
})
table = pd.read_csv(edition.parent / '02_Data' / '趋势分级与面积核对.csv')
pct = table['原趋势表面积_km2占比_pct'].to_numpy()
red, blue = '#E37450', '#3C86B7'
fig = plt.figure(figsize=(8.6, 3.16), layout='constrained')
gs = fig.add_gridspec(2, 1, height_ratios=[1, 3.4])
summary = fig.add_subplot(gs[0,0])
summary.axis('off')
for pos, name, val, color in zip([.20,.5,.80], ['退化', '基本不变', '改善'],
                                  [sum(pct[:3]), pct[3], sum(pct[4:])], [red, '#333333', blue]):
    summary.text(pos,.86,name,ha='center',va='center',fontsize=11,transform=summary.transAxes)
    summary.text(pos,.29,f'{val:.2f}%',ha='center',va='center',fontsize=16,
                 fontweight='bold',color='black',transform=summary.transAxes)
ax = fig.add_subplot(gs[1,0])
rank = np.arange(3)
neg, pos = pct[2::-1], pct[4:]
ax.barh(rank,-neg,height=.40,color=red,zorder=3)
ax.barh(rank,pos,height=.40,color=blue,zorder=3)
for i,(n,p) in enumerate(zip(neg,pos)):
    ax.text(-n-1.35,i,f'{n:.2f}%',ha='right',va='center',fontsize=10)
    ax.text(p+1.35,i,f'{p:.2f}%',ha='left',va='center',fontsize=10)
ax.axvline(0,color='#7B7B7B',lw=.9,zorder=2)
ax.set(xlim=(-76,78), ylim=(2.92,-.42), yticks=rank,
       yticklabels=['轻度','中度','明显'], xticks=np.arange(-60,61,20),
       xlabel='面积占比（%）')
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{abs(x):g}'))
ax.tick_params(axis='y',length=0,labelsize=11)
ax.tick_params(axis='x',labelsize=10)
ax.grid(axis='x',lw=.65,color='#E4E4E4',zorder=0)
ax.text(-37,2.62,'← 退化方向',ha='center',va='center',color='#000000',fontsize=18)
ax.text(37,2.62,'改善方向 →',ha='center',va='center',color='#000000',fontsize=18)
fig.savefig(out / '05-diverging-trends.png',dpi=350,facecolor='white')
fig.savefig(out / '05-diverging-trends.svg',facecolor='white')
plt.close(fig)
