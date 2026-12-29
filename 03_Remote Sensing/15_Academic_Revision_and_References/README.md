# 长沙市植被覆盖度论文 · 学术文字修订与文献核验版

- [修订版 Word（5 页）](Changsha-academic-revision.docx)
- [修订版 PDF（5 页）](Changsha-academic-revision.pdf)
- [引文核验与原论文核对表（不占正文页数）](citation-verification.md)

## 修订说明

- 以 `main` 分支提交 `e54c8a6` 的 `../14_Equation_and_Citations/Changsha-formula-and-citations.docx` 为底稿直接修改，并对照用户补充提供的“研一遥感期末.zip”（含《论文原文.docx》、`NDVI重分类趋势.xls`、散点原图及 23 期 FVC 图件）完成二次核对与修正，完整保留原底稿目录不动。
- 完整保留原稿 6 幅图件（逐字节一致）、配色与编号、白底黑线三线表 1、两个居中且编号右对齐的可编辑 Word 公式（式（1）、式（2））、黑色文字、单倍行距、零段前段后间距、连续分页及不加千位空格的面积写法。
- 按遥感论文规范逐段重构并补充一手核实信息：交代 6 区 3 县（市）研究范围、2023 年行政边界矢量 ArcGIS 裁剪与地理空间数据云来源；客观呈报 MOD13Q1 标称 250 m 与原记录 1 km 及趋势面表 585 个 `1 km²` 单像元面的尺度线索并严守待核实边界；精准刻画图 6 中部外缘退化集聚、中心核心局部夹杂改善斑块与外围广布轻度改善的空间格局，以及中度及明显退化 `4.09%` 超同级改善 `1.97%` 两倍的幅度不对称；彻底排除原论文中的地理误写、表 1 排序颠倒及无数据支撑的因果推断。
- 参考文献由 8 条扩充并联网核验至 **13 条**（严格按 GB/T 7714—2015 顺序编码制重排 `[1]`–`[13]`，全部带可点击的一一对应 DOI 链接）：保留并修正原有 8 条，新增 5 条高相关经典与 2025—2026 年文献。

## 复现方式

在当前目录运行 `python3 revise_manuscript.py` 可基于 `../14_Equation_and_Citations/Changsha-formula-and-citations.docx` 生成修订版 Word，再通过 `libreoffice --headless --convert-to pdf Changsha-academic-revision.docx` 导出 5 页 PDF。
