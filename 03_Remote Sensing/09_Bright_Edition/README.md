# 长沙市植被覆盖度论文 · 明亮配色版

独立版本。上一版见 [08_Visual_Edition](../08_Visual_Edition/README.md)。本文保留长沙市2000—2022年研究范围与统计口径，使用单倍行距，PDF为A4五页。

- [打开新版 PDF](Changsha-bright-edition.pdf)
- [下载新版 Word](Changsha-bright-edition.docx)
- [主图与备选图下载包](Changsha-bright-figures.zip)
- [四张备选图总览](alternatives/00-options-overview.png)

## 本版图表

| 编号 | 内容 |
|---|---|
| [图1](figures/01-fvc-map-atlas.png) | 长沙区位及三期FVC空间格局 |
| 表1 | 五级FVC阈值、面积及占比。替换上一版的覆盖度比例带。 |
| [图2](figures/02-annual-trends.png) | 蓝色NDVI与玫粉色FVC年度曲线，以及前后两段均值 |
| [图3](figures/03-annual-anomaly-heatmap.png) | 将备选A纳入正文，显示各年相对自身序列均值的距平 |
| [图4](figures/04-diverging-trends.png) | 橙色退化、蓝色改善，基本不变单列 |
| [图5](figures/05-trend-map.png) | 长沙NDVI像元趋势空间图 |

色彩来自用户给出的两套参考图。年度曲线选用参考中的蓝色 `#497AB7` 和玫粉 `#DD7389`。距平色带采用蓝、浅蓝、薄荷浅绿、淡黄、杏橙、珊瑚橙，零值置于浅色中心。分段坡度图、覆盖等级面积点图和趋势排序图均同步更新。两张空间地图保留各自的原分类色标。

制图从相邻的核对数据和地图读取。运行 `draw_figures.py` 重绘图件，运行 `build_manuscript.py` 生成Word。PDF使用LibreOffice导出。书目核验见[上一版记录](../08_Visual_Edition/reference-check.md)。
