"""Run with the extracted attachment directory and the standalone paper PDF."""
import hashlib
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from fontTools.ttLib import TTFont
import numpy as np
import pandas as pd
import xlrd
from docx import Document
from PIL import Image, ImageOps
from scipy.ndimage import find_objects, label

root = Path(__file__).resolve().parents[1]
source, paper = map(Path, sys.argv[1:3])
data = root / '02_Data'
figures = root / '04_Figures'
font_path = Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
font_directory = tempfile.TemporaryDirectory()
plot_font = Path(font_directory.name) / 'NotoSansCJKsc.otf'
with TTFont(font_path, fontNumber=2) as font:
    font.save(plot_font)
font_manager.fontManager.addfont(plot_font)
plt.rcParams.update({'font.family': 'Noto Sans CJK SC', 'axes.unicode_minus': False,
                     'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
def save_table(frame, name):
    frame.to_csv(data / f'{name}.csv', index=False, encoding='utf-8-sig')

original = source / '论文原文.docx'
with ZipFile(original) as word:
    contents = [(f'论文原文.docx!/{name}', word.read(name)) for name in word.namelist()
                if name.startswith(('word/media/', 'word/embeddings/')) and not name.endswith('/')]
    location = word.read('word/media/image1.jpeg')
entries = [(item.name, item.read_bytes()) for item in sorted(source.iterdir()) if item.is_file()]
entries += [(paper.name, paper.read_bytes())] + contents
inventory = pd.DataFrame([(name, len(body), hashlib.sha256(body).hexdigest()) for name, body in entries],
                         columns=['文件', '字节', 'SHA256'])
inventory['相同字节组大小'] = inventory.groupby('SHA256')['SHA256'].transform('size')
save_table(inventory, '文件清单')

book = xlrd.open_workbook(source / 'NDVI重分类趋势.xls')
trend, grading = book.sheets()
assert (trend.nrows, trend.ncols, grading.nrows, grading.ncols) == (1685, 6, 7, 4)
faces = pd.DataFrame([trend.row_values(i) for i in range(1, trend.nrows)], columns=trend.row_values(0))
assert faces.notna().all().all() and faces.OBJECTID.is_unique and faces.Id.is_unique
assert set(faces.gridcode) == set(range(1, 8)) and (faces.iloc[:, 3:] > 0).all().all()
group = faces.groupby('gridcode').agg(面数=('OBJECTID', 'size'), Shape_Area=('Shape_Area', 'sum'),
                                    AREA=('AREA', 'sum')).reset_index()
group['类别'] = ['明显退化', '中度退化', '轻度退化', '基本不变', '轻度改善', '中度改善', '明显改善']
group['原趋势表面积_km2'] = [125.826994, 356.0773168, 1194.884823, 1999.35797,
                           7886.845277, 218.6676609, 13.22889338]
group['Shape_Area除以百万'] = group.Shape_Area / 1e6
group['与原趋势表差_km2'] = group['Shape_Area除以百万'] - group['原趋势表面积_km2']
for col in ['Shape_Area', 'AREA', '原趋势表面积_km2']:
    group[col + '占比_pct'] = 100 * group[col] / group[col].sum()
group['归并'] = ['退化'] * 3 + ['基本不变'] + ['改善'] * 3
save_table(group, '趋势分级与面积核对')
summary = group.groupby('归并', sort=False)[['面数', '原趋势表面积_km2', '原趋势表面积_km2占比_pct',
                                          'Shape_Area占比_pct', 'AREA占比_pct']].sum().reset_index()
save_table(summary, '趋势三类汇总')
cover = pd.DataFrame([[cell.text.strip() for cell in row.cells]
                      for row in Document(original).tables[0].rows[1:]],
                     columns=['等级', '类别', '原表面积_km2', '原表占比'])
cover['分级标准'] = [grading.cell_value(i, 2) for i in range(2, 7)]
cover['原表面积_km2'] = cover['原表面积_km2'].astype(float)
cover['重算占比_pct'] = 100 * cover['原表面积_km2'] / cover['原表面积_km2'].sum()
save_table(cover, '覆盖度结构_统计期未标明')
save_table(pd.DataFrame([grading.row_values(i) for i in range(grading.nrows)],
                        columns=['A', 'B', 'C', 'D']), 'Sheet1逐行核对')

def read_markers(name, x_2000, x_2025, y_top, y_bottom, v_top, v_bottom):
    rgb = np.asarray(Image.open(source / name).convert('RGB'))
    # Excel scatter marker fill, excluding the plot grid and the legend.
    blue = np.all(rgb == [91, 155, 213], axis=2)
    blue[:y_top] = False
    blue[y_bottom + 1:] = False
    components, _ = label(blue)
    centers = []
    for index, bounds in enumerate(find_objects(components), 1):
        local = components[bounds] == index
        if local.sum() < 60:
            continue
        y, x = np.nonzero(local)
        cx, cy = x.mean() + bounds[1].start, y.mean() + bounds[0].start
        year = 2000 + 25 * (cx - x_2000) / (x_2025 - x_2000)
        assert abs(year - round(year)) < 0.07
        value = v_top + (v_bottom - v_top) * (cy - y_top) / (y_bottom - y_top)
        centers.append((round(year), cx, cy, value))
    result = pd.DataFrame(centers, columns=['年份', 'x_px', 'y_px', '图读值']).sort_values('年份')
    assert list(result['年份']) == list(range(2000, 2023))
    return result

fits = []
time_figure, axes = plt.subplots(2, 1, figsize=(7, 4.1), sharex=True, layout='constrained')
for index, (name, args) in enumerate([
    ('NDVI', (179, 768, 80, 344, .78, .70)),
    ('FVC', (178, 763, 80, 353, .76, .66))
]):
    points = read_markers(f'{name}时间变化趋势图.png', *args)
    y = points['图读值'].to_numpy()
    x = points['年份'].to_numpy()
    slope, intercept = np.polyfit(x - 2000, y, 1)
    fit = intercept + slope * (x - 2000)
    r2 = 1 - np.sum((y - fit)**2) / np.sum((y - y.mean())**2)
    points['线性拟合'] = fit
    points['同比绝对差'] = points['图读值'].diff()
    save_table(points, f'{name}年度序列_图读近似')
    fits.append([name, y[0], y[-1], y[-1]-y[0], y.min(), x[y.argmin()], y.max(), x[y.argmax()],
                 slope, r2, y[:11].mean(), y[11:].mean()])
    ax = axes[index]
    ax.plot(x, y, 'o-', ms=3, lw=1, color=['#285c74', '#397451'][index], label='原图读数')
    ax.plot(x, fit, '--', lw=1.3, color='#777777', label='线性拟合')
    ax.set_ylabel(f'{name}（无量纲）')
    ax.grid(axis='y', alpha=.22)
    ax.text(.01, .93, f'斜率 {slope:+.4f}/年，R² = {r2:.2f}', transform=ax.transAxes, va='top')
axes[0].legend(loc='lower right', frameon=False, ncol=2, fontsize=8)
axes[1].set(xlabel='年份', xticks=[2000, 2005, 2010, 2015, 2020, 2022])
time_figure.savefig(figures / '年度变化_图读近似.png', dpi=240)
save_table(pd.DataFrame(fits, columns=['指标','2000','2022','首尾差','最小值','最小年份','最大值',
                                     '最大年份','线性斜率每年','R2','2000—2010均值','2011—2022均值']),
           '年度拟合与分段_图读近似')
fig, ax = plt.subplots(figsize=(6.8, 3.05), layout='constrained')
shares = group['原趋势表面积_km2占比_pct']
bars = ax.barh(group['类别'], shares, color=['#ad6850']*3+['#a1a5a9']+['#488360']*3)
ax.invert_yaxis()
ax.bar_label(bars, labels=[f'{v:.2f}%' for v in shares], padding=4, fontsize=9)
ax.set(xlabel='趋势分类面积占比（%）', xlim=(0, 78))
ax.grid(axis='x', alpha=.22)
fig.savefig(figures / '趋势七类面积占比.png', dpi=240)
(figures / '研究区位置.jpg').write_bytes(location)
for year in [2000, 2011, 2022]:
    ImageOps.contain(Image.open(source / f'{year}.jpg'), (1800, 1800)).save(
        figures / f'FVC_{year}.jpg', quality=94)
ImageOps.contain(Image.open(source / '植被覆盖度变化趋势.jpg'), (1850, 1850)).save(
    figures / '原趋势空间图.jpg', quality=94)
print(pd.DataFrame(fits).to_string(index=False, header=False))
print(group.to_string(index=False))
print(summary.to_string(index=False))
print(cover.to_string(index=False))
