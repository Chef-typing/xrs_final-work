# 长沙市植被覆盖度论文 · 图表与排版修订版

- [论文 PDF · 5 页](Changsha-layout-refinement.pdf)
- [可编辑 Word](Changsha-layout-refinement.docx)
- [双色趋势图 PNG](figures/05-diverging-trends.png) · [SVG](figures/05-diverging-trends.svg)
- [23 幅 FVC 分级图集](../10_Manuscript_Edition/Changsha-FVC-Atlas-2000-2022.pdf)

图1单独放在第2.1节的研究区介绍下方。五期FVC地图移为图2，并增设统一图例，沿用地图分类色阶。上一版的图4顺延为图5，以橙色表示退化、蓝色表示改善，黑字单列基本不变。两个方向标签及箭头从9 pt增至18 pt。表1为白底、黑线三线表。

左右页边距由2.10 cm调整为1.65 cm。保留单倍行距、零段前段后间距及自然分页。文字进一步区分年度高低、像元斜率方向与需另行核实的持续变化。主要统计数据和参考文献沿用[上一版](../11_Expanded_Manuscript/README.md)。

复现图件时运行 `build_figures.py`，并传入原始ZIP的解压目录。运行 `build_manuscript.py` 生成Word，再使用LibreOffice导出PDF。
