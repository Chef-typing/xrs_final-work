# 长沙市植被覆盖度论文 · 学术文字修订与文献核验版

- [修订版 Word（5 页，满版均衡排布）](Changsha-academic-revision.docx)
- [修订版 PDF（5 页，各页填充度 90%–98%）](Changsha-academic-revision.pdf)
- [引文核验与原论文核对表（不占正文页数）](citation-verification.md)

## 修订说明

- 以 `main` 分支提交 `e54c8a6` 的 `../14_Equation_and_Citations/Changsha-formula-and-citations.docx` 为底稿直接修改，并对照用户提供的“研一遥感期末.zip”（含《论文原文.docx》、`NDVI重分类趋势.xls`、散点原图及 23 期 FVC 图件）完成一手核对与修正，完整保留原底稿目录不动。
- 完整保留原稿 6 幅图件（逐字节一致）、配色与编号、白底黑线三线表 1、两个居中且编号右对齐的可编辑 Word 公式（式（1）、式（2））、黑色文字、单倍行距、零段前段后间距、连续分页及不加千位空格的面积写法。
- 消除图 3 与图 4、图 5 与图 6 连续堆叠造成的版面留白：在图 3 与图 4 之间插入距平分析过渡段，在图 5 与图 6 之间插入七级幅度不对称性与 1684 条面记录核验分析段，使全稿 5 页紧凑饱满（各页有效填充度约 90%–98%），且全文严格控制在 5 页内。
- 参考文献由 8 条扩充并联网核验至 **15 条**（严格按 GB/T 7714—2015 顺序编码制重排 `[1]`–`[15]`，全部带可点击的一一对应 DOI 链接）：保留并修正原有 8 条，新增 7 条高相关经典与 2025—2026 年文献。

## 复现方式

在当前目录运行 `python3 revise_manuscript.py` 可基于 `../14_Equation_and_Citations/Changsha-formula-and-citations.docx` 生成修订版 Word，再通过 `libreoffice --headless --convert-to pdf Changsha-academic-revision.docx` 导出 5 页 PDF。
