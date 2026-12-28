# 长沙市植被覆盖度论文 · 图文增强版

本文沿用2000—2022年长沙市研究范围及既有数值，改进图文对应关系。PDF为A4五页，正文为单倍行距。仓库中的 [初版PDF](../06_Report/最终实验报告.pdf) 和 [初版Word](../06_Report/最终实验报告.docx) 单独保留。

- [图文增强版 PDF](Changsha-visual-edition.pdf)
- [图文增强版 Word](Changsha-visual-edition.docx)
- [主图与备选图下载包](Changsha-figure-pack.zip)
- [本版引文核验记录](reference-check.md)

## 正文用图

| 图号 | 表达形式 | 解读重点 |
|---|---|---|
| 1 | [区位与三期FVC图组](figures/01-fvc-map-atlas.png) | 对照首年、中间年份和末年的空间格局 |
| 2 | [五级覆盖度比例带](figures/02-fvc-composition.png) | 五级阈值、占比与高、中高两类的合计优势 |
| 3 | [两指标年际曲线与分段点线](figures/03-annual-trends.png) | 对照年际波动、线性拟合与分段均值 |
| 4 | [按严重程度配对的双向条形](figures/04-diverging-trends.png) | 对照两种方向的面积，基本不变单列 |
| 5 | [像元趋势地图](figures/05-trend-map.png) | 保留用户原趋势图的符号、方向及位置 |

## 备选表达

[打开四图总览](alternatives/00-options-overview.png)

| 方案 | 适合阅读的问题 |
|---|---|
| [A · 年度距平热图](alternatives/A-annual-anomaly-heatmap.png) | 哪些年份明显高于或低于自身序列均值？两个指标是否同向？ |
| [B · 分段均值坡度图](alternatives/B-period-slopegraph.png) | 两个指标的前后期均值相差多少？ |
| [C · 覆盖等级面积点图](alternatives/C-fvc-area-dotplot.png) | 各等级的面积和比例分别是多少？ |
| [D · 七级趋势排序](alternatives/D-trend-rank.png) | 哪些趋势类型的面积排名靠前？ |

## 制图与复现

统计图借鉴 ColorBrewer [BrBG 发散色带](https://github.com/d3/d3-scale-chromatic/blob/main/src/diverging/BrBG.js)，以青绿与赭金区分指标或趋势方向，配合直接标签、线型和位置。FVC等级采用由浅到深的配色。原地图色阶保留，地图与统计图分别读取自身图例。距平为每年图读值减去同指标23年图读均值，分段沿用2000—2010年和2011—2022年。未添加没有数据支持的显著性标记，也未对序列平滑。

五张正文图和四张备选图由 `draw_figures.py` 读取相邻的 `02_Data` 和 `04_Figures` 目录生成。需要 Python、NumPy、pandas、Matplotlib、Pillow、fontTools 和 Noto Sans CJK SC。`build_manuscript.py` 使用 python-docx 写入Word，PDF由LibreOffice导出。
