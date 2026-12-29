# 长沙市植被覆盖度论文 · 学术文字修订与文献核验版

- [修订版 Word（5 页）](Changsha-academic-revision.docx)
- [修订版 PDF（5 页）](Changsha-academic-revision.pdf)
- [引文核验表（不占正文页数）](citation-verification.md)

## 修订说明

- 以 `main` 分支提交 `e54c8a6` 中的 `../14_Equation_and_Citations/Changsha-formula-and-citations.docx` 为底稿直接修改，完整保留原底稿目录不动。
- 完整保留原稿 6 幅图件（逐字节一致）、配色与编号、白底黑线三线表 1、两个居中且编号右对齐的可编辑 Word 公式（式（1）、式（2））、黑色文字、单倍行距、零段前段后间距、连续分页及不加千位空格的面积写法。
- 按遥感论文结构逐段重构：引言聚焦市域年际均值与像元空间趋势并置分析的必要性并提出三项研究问题；方法明确指标含义、统计口径与精度边界；结果紧扣 6 图 1 表提炼发现（包括中度及明显退化面积 `4.09%` 超同级改善 `1.97%` 两倍的幅度不对称）；讨论区分观察结果、可能机制、外部对照与待检验问题；结论逐项回答研究问题。
- 参考文献由 8 条扩充并核验至 **13 条**（严格按 GB/T 7714—2015 顺序编码制重排 `[1]`–`[13]`，全部带可点击的一一对应 DOI 链接）：保留并联网复核原有 8 条（含将 MOD13Q1 升级为 NASA LP DAAC 官方 DOI、修正 Carlson & Ripley 1997 引用范围、补全 Ma et al. 2025 期号及按实际在线发表状态著录 Sotomayor et al. 2027/2026-12-15），新增 5 条高相关文献（1 条经典线性像元二分模型文献 + 4 条 2025—2026 年遥感与城市植被研究）。

## 复现方式

在当前目录运行 `python3 revise_manuscript.py` 可基于 `../14_Equation_and_Citations/Changsha-formula-and-citations.docx` 生成修订版 Word，再通过 `libreoffice --headless --convert-to pdf Changsha-academic-revision.docx` 导出 5 页 PDF。
