# 长沙市植被覆盖度论文 · 连续排版修订版

- [论文 PDF · 5 页](Changsha-manuscript-edition.pdf)
- [可编辑 Word](Changsha-manuscript-edition.docx)
- [23 幅 FVC 分级图集 · 8 页](Changsha-FVC-Atlas-2000-2022.pdf)
- [23 幅图件年份索引](map-year-index.csv)
- [正文典型年份地图组合](figures/01-fvc-map-atlas.jpg)

本文采用连续分页，取消手动章节分页和段前段后间距。正文、标题、图表题注、表格和文献均采用单倍行距。统计图沿用[明亮配色版](../09_Bright_Edition/README.md)。修订了术语解释、取样依据、空间格局与年际变化之间的连接，以及对图读近似值、像元斜率和生态解释范围的说明。已有[引用核验记录](../08_Visual_Edition/reference-check.md)继续适用。

正文图1选入2000、2011、2013、2020和2022年，分别用于起止年对照，以及比较FVC低值、NDVI低值和NDVI高值背景下的覆盖空间格局。这五幅地图的文件名和图内年份一致。全套材料是年度FVC分级图。目视逐张对照发现六幅图的文件名和图内年份不同，索引照录两个年份，图集中按文件名排序并标记“待核”。图内同时有两幅标作2006年，无法据此补认2009年。没有改写原始图件的年份。

用 Python 运行 `build_atlas.py` 并传入用户ZIP的解压目录，可复现图集、年份索引和图1。运行 `build_manuscript.py` 可生成Word，PDF由LibreOffice导出。
