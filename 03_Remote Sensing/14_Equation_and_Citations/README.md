# 长沙市植被覆盖度论文 · 公式与文献修订版

[PDF · 5 页](Changsha-formula-and-citations.pdf) · [Word](Changsha-formula-and-citations.docx)

- NDVI与FVC采用可编辑的Word公式，单独居中，编号右对齐。
- 标题、正文、页眉、页码、图表题注、表格、引文及重绘统计图的文字统一使用黑色。保留来源地图原有色阶与标注。
- 正文仅解释代表年份的选取依据，未附图集，也未更改输入地图。
- 数值中的千位分隔空格已去掉。保留五页、单倍行距和连续分页。上一版保存在[原目录](../13_Data_and_Authorship/README.md)。

本版新增三条文献。Tucker（1979）的书目信息与DOI见[JPL代码资料](https://github.com/JPL-Evapotranspiration-Algorithms/VCD43NRT)。Carlson与Ripley（1997）的书目信息与DOI见[JPL算法仓库](https://github.com/JPL-Evapotranspiration-Algorithms/carlson-fractional-vegetation-cover)。Sotomayor等（2025）的论文书目信息与DOI见[作者配套仓库](https://github.com/LNSOTOM/fvc_composition)。原引用见[已有核验记录](../08_Visual_Edition/reference-check.md)，序号随正文首次出现的位置更新。

运行 `draw_statistical_figures.py` 可重绘年度曲线与热图。运行 `draw_map_plate_and_trends.py` 并传入用户ZIP的解压目录可生成典型年份图和趋势统计图。运行 `build_manuscript.py` 可生成Word，PDF由LibreOffice导出。
