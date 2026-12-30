"""
基于官方 MATLAB R2025b 实际运行老师原代码（ann_naive.m 与 ann_pbl.m）的原生结果，
生成简洁规范的课程实验 Word 报告：
  - 直接嵌入 MATLAB R2025b 原生导出的 5 张高清 PNG（图1、图2a/2b、图4a/4b）+ 1 张测试指标数据对比图（图3）
  - 所有定量数据全部来自 03_实验结果数据/MATLAB_R2025b_实验结果汇总.json
  - 全文文字统一纯黑色（#000000），标准三线表，宋体 + Times New Roman
"""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = BASE_DIR / "03_实验结果数据"
FIG_DIR = BASE_DIR / "04_实验结果图"
REPORT_DIR = BASE_DIR / "05_实验报告"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

BLACK = RGBColor(0, 0, 0)


def set_run_font(run, east_asia: str = "宋体", ascii_font: str = "Times New Roman", size_pt: float = 11.0, bold: bool = False) -> None:
    run.font.name = ascii_font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = BLACK
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), ascii_font)
    rFonts.set(qn("w:hAnsi"), ascii_font)
    rFonts.set(qn("w:cs"), ascii_font)
    rFonts.set(qn("w:eastAsia"), east_asia)


def add_body_p(doc: Document, text: str, indent: bool = True, space_after: float = 4.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.4
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(22)
    r1 = p.add_run(text)
    set_run_font(r1, east_asia="宋体", size_pt=11.0, bold=False)
    return p


def add_heading_1(doc: Document, text: str):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(11)
    pf.space_after = Pt(4.5)
    pf.line_spacing = 1.25
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, east_asia="黑体", size_pt=13.0, bold=True)
    return p


def add_heading_2(doc: Document, text: str):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(7)
    pf.space_after = Pt(3)
    pf.line_spacing = 1.25
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, east_asia="黑体", size_pt=11.5, bold=True)
    return p


def add_single_figure(doc: Document, img_path: Path, caption: str, width_cm: float = 13.5):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(5)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(6)
    p_cap.paragraph_format.line_spacing = 1.2
    set_run_font(p_cap.add_run(caption), east_asia="宋体", size_pt=9.5, bold=False)


def add_pair_figures(
    doc: Document,
    left_path: Path,
    left_sub: str,
    right_path: Path,
    right_sub: str,
    caption: str,
    each_width_cm: float = 7.4,
):
    """Place two native MATLAB PNG figures side-by-side cleanly in a borderless 2-column table."""
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tbl._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
            '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
            "</w:tblBorders>"
        )
    )
    for row in tbl.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    col_w = Cm(each_width_cm + 0.4)
    # Row 0: images
    for j, img_p in enumerate([left_path, right_path]):
        cell = tbl.rows[0].cells[j]
        cell.width = col_w
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=30, bottom=25, left=40, right=40)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(img_p), width=Cm(each_width_cm))

    # Row 1: sub-labels (a) / (b)
    for j, sub_txt in enumerate([left_sub, right_sub]):
        cell = tbl.rows[1].cells[j]
        cell.width = col_w
        set_cell_margins(cell, top=15, bottom=25, left=40, right=40)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.keep_with_next = True
        set_run_font(p.add_run(sub_txt), east_asia="宋体", size_pt=9.2, bold=False)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(2)
    p_cap.paragraph_format.space_after = Pt(6)
    p_cap.paragraph_format.line_spacing = 1.2
    set_run_font(p_cap.add_run(caption), east_asia="宋体", size_pt=9.5, bold=False)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for side, spec in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        el = tcBorders.find(qn(f"w:{side}"))
        if el is None:
            el = OxmlElement(f"w:{side}")
            tcBorders.append(el)
        if spec is None:
            el.set(qn("w:val"), "nil")
        else:
            val, sz, color = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)


def set_cell_margins(cell, top=55, bottom=55, left=75, right=75):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, v in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def add_three_line_table(doc: Document, title: str, headers: list[str], rows: list[list[str]], col_widths_cm: list[float], alignments: list[int] | None = None):
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(6)
    p_t.paragraph_format.space_after = Pt(3)
    p_t.paragraph_format.keep_with_next = True
    set_run_font(p_t.add_run(title), east_asia="黑体", size_pt=10.0, bold=True)

    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
            '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
            "</w:tblBorders>"
        )
    )

    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))

    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=60, bottom=60, left=70, right=70)
        set_cell_shading(cell, "F2F2F2")
        set_cell_borders(cell, top=("single", 12, "000000"), bottom=("single", 6, "000000"))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        set_run_font(p.add_run(h_text), east_asia="宋体", size_pt=9.5, bold=True)

    n_rows = len(rows)
    for i, rdata in enumerate(rows):
        row = table.rows[i + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        is_last = (i == n_rows - 1)
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=46, bottom=46, left=70, right=70)
            if is_last:
                set_cell_borders(cell, bottom=("single", 12, "000000"))
            else:
                set_cell_borders(cell, bottom=("single", 2, "D9D9D9"))
            p = cell.paragraphs[0]
            p.alignment = alignments[j] if alignments else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            set_run_font(p.add_run(val), east_asia="宋体", size_pt=9.5, bold=False)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    set_run_font(p.add_run("— "), east_asia="宋体", size_pt=9.5)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    r_pg = p.add_run()
    set_run_font(r_pg, east_asia="宋体", size_pt=9.5)
    r_pg._r.append(fld1)
    r_pg._r.append(instr)
    r_pg._r.append(fld2)
    r_pg._r.append(fld3)
    set_run_font(p.add_run(" —"), east_asia="宋体", size_pt=9.5)


def main() -> None:
    with open(OUT_DIR / "MATLAB_R2025b_实验结果汇总.json", "r", encoding="utf-8") as f:
        res = json.load(f)

    n = res["naive_ann"]
    p = res["pbl_ann"]

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.4)
    sec.bottom_margin = Cm(2.3)
    sec.left_margin = Cm(2.6)
    sec.right_margin = Cm(2.6)
    add_page_number_footer(sec)

    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(11)
    doc.styles["Normal"].font.color.rgb = BLACK

    # =========================================================================
    # 标题与抬头信息
    # =========================================================================
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(4)
    set_run_font(p_sub.add_run("《地理人工智能建模》课程实验报告"), east_asia="黑体", size_pt=12.0, bold=False)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(2)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing = 1.25
    set_run_font(p_title.add_run("广州市城市内涝易发性建模实验（Naive ANN 与 PBL-ANN 对比）"), east_asia="黑体", size_pt=15.0, bold=True)

    info_tbl = doc.add_table(rows=2, cols=4)
    info_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    info_tbl.autofit = False
    info_tbl._tbl.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="8" w:color="000000"/>'
            '<w:bottom w:val="single" w:sz="8" w:color="000000"/>'
            '<w:left w:val="nil"/><w:right w:val="nil"/>'
            '<w:insideH w:val="single" w:sz="2" w:color="CCCCCC"/><w:insideV w:val="nil"/>'
            "</w:tblBorders>"
        )
    )
    meta_data = [
        [("课程名称：", True), ("地理人工智能建模", False), ("专　　业：", True), ("城乡规划", False)],
        [("姓　　名：", True), ("______________", False), ("学　　号：", True), ("______________", False)],
    ]
    meta_w = [2.4, 5.4, 2.4, 5.4]
    for r_idx, row_spec in enumerate(meta_data):
        row = info_tbl.rows[r_idx]
        for c_idx, (txt, is_b) in enumerate(row_spec):
            cell = row.cells[c_idx]
            cell.width = Cm(meta_w[c_idx])
            set_cell_margins(cell, top=50, bottom=50, left=50, right=50)
            p_cell = cell.paragraphs[0]
            p_cell.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p_cell.paragraph_format.space_before = Pt(0)
            p_cell.paragraph_format.space_after = Pt(0)
            set_run_font(p_cell.add_run(txt), east_asia="宋体", size_pt=10.5, bold=is_b)

    sp0 = doc.add_paragraph()
    sp0.paragraph_format.space_after = Pt(4)

    # =========================================================================
    # 一、实验目的
    # =========================================================================
    add_heading_1(doc, "一、实验目的")
    add_body_p(
        doc,
        "在城市内涝研究中，实际能够收集到的往往只有曾经发生过积水的历史点位（正样本），而缺乏“绝对不会积水”的负样本，因此建模时通常在全市范围随机抽取一批背景点参与训练。本次实验在 MATLAB R2025b 环境下直接运行老师提供的两套原始建模代码（ann_naive.m 与 ann_pbl.m），基于广州市 30 米分辨率地理环境因子与历史内涝样本，分别构建传统人工神经网络模型（Naive ANN）与正样本-背景样本校准模型（PBL-ANN），生成特征分布图、测试集 ROC 曲线与全市内涝概率预测图，并对两类模型的预测结果进行简要对比分析。",
    )

    # =========================================================================
    # 二、数据与实验过程
    # =========================================================================
    add_heading_1(doc, "二、数据与实验过程")
    add_body_p(
        doc,
        "研究区为广州市全域（WGS 1984 UTM Zone 49N 投影，空间分辨率 30 m），栅格尺寸为 5,136 行 × 3,729 列，其中有效陆域像元 8,019,597 个（面积约 7,217.64 km²），研究区外以 -9999 标记。实验数据包括训练集 tra_1.csv（2,283 个点：正样本 389 个、背景样本 1,894 个）、测试集 tst_1.csv（909 个点：正样本 143 个、背景样本 766 个）、空间头文件 head.mat 以及全区像元表 allpixel.csv（共 1,915 万行）。输入特征共 14 个归一化环境因子，包括高程（dem）、坡度（slope）、坡向、平面与剖面曲率、地形位置与湿度指数等地形水文条件，降雨量（rainfall），以及土地利用（landuse2）、植被指数（ndvi）、距道路距离（dis2road）等城市建设相关因子。",
    )
    add_body_p(
        doc,
        f"实验运行环境为 MATLAB R2025b（Update 7，安装 Deep Learning Toolbox、Statistics and Machine Learning Toolbox 与 Image Processing Toolbox），不修改老师原始脚本，依次运行 ann_naive.m（耗时 {n['elapsed_sec']:.1f} 秒）和 ann_pbl.m（耗时 {p['elapsed_sec']:.1f} 秒）。两套脚本均使用相同随机种子（rng('default')）和单隐层前馈神经网络（patternnet(15)，训练集按 75% 训练、25% 验证划分）。主要差异在于：Naive ANN 直接将背景样本视作无内涝负样本输出概率；PBL-ANN 先基于训练集正样本估算抽样校准常数 c（运行结果为 c = {p['c_calibration']:.4f}），再通过公式 P_cal = [(1 - c) / c] × [p / (1 - p)] 对测试集和全区像元的概率进行校准（大于 1 截断为 1），并分别导出 ANN_naive.asc 和 ANN_pbl.asc 栅格结果。",
    )

    # =========================================================================
    # 三、实验结果与分析
    # =========================================================================
    add_heading_1(doc, "三、实验结果与分析")

    add_heading_2(doc, "3.1 研究区特征因子分布图")
    add_body_p(
        doc,
        "图 1 为运行代码后弹出的第一幅原生结果图（Feature map），对应全区数据第 2 列——归一化数字高程（DEM）。图中亮度越高表示海拔越高，越暗表示地势越低平。从空间形态上看，广州市地势总体呈“东北高、西南低”格局：北部从化、增城一带以中高海拔山地丘陵为主，而中南部中心城区及珠江口沿岸地势平坦低洼，在强降雨条件下更易出现汇水积涝。",
    )
    add_single_figure(
        doc,
        FIG_DIR / "图1_MATLAB输出_特征因子分布图.png",
        "图 1  MATLAB 输出的研究区特征因子分布图（Feature map：归一化高程 DEM）",
        width_cm=8.4,
    )

    add_heading_2(doc, "3.2 模型 ROC 曲线与测试集精度分析")
    add_body_p(
        doc,
        "两套代码在 909 个测试样本上分别输出了默认阈值（0.5）与最佳阈值（由 MF2.m 自动搜索得到）下的校准 F-score、召回率（Recall）、精确率（Precision），并绘制了传统正负样本假设下的 ROC 曲线（绿线 PB）和背景样本校准后的 ROC 曲线（红线 PBC）。具体运行指标与输出图见表 1、图 2 和图 3。",
    )

    add_three_line_table(
        doc,
        "表 1  Naive ANN 与 PBL-ANN 模型测试集运行指标对比（MATLAB R2025b）",
        ["评估指标", "Naive ANN", "PBL-ANN（校准后）", "变化"],
        [
            ["校准常数 c", "未校准", f"{p['c_calibration']:.4f}", "—"],
            ["最优阈值 p_best", f"{n['p_best']:.4f}", f"{p['p_best']:.4f}", f"{p['p_best'] - n['p_best']:+.4f}"],
            ["默认阈值 (0.5) F-score", f"{n['F_default']:.4f}", f"{p['F_default']:.4f}", f"{p['F_default'] - n['F_default']:+.4f}"],
            ["默认阈值 (0.5) 召回率 Recall", f"{n['r_default']:.4f}", f"{p['r_default']:.4f}", f"{p['r_default'] - n['r_default']:+.4f}"],
            ["默认阈值 (0.5) 精确率 Precision*", f"{n['p_default']:.4f}", f"{p['p_default']:.4f}", f"{p['p_default'] - n['p_default']:+.4f}"],
            ["最优阈值 F-score", f"{n['F_best']:.4f}", f"{p['F_best']:.4f}", f"{p['F_best'] - n['F_best']:+.4f}"],
            ["传统 PB-AUCROC（绿线）", f"{n['auc_roc_pb']:.4f}", f"{p['auc_roc_pb']:.4f}", f"{p['auc_roc_pb'] - n['auc_roc_pb']:+.4f}"],
            ["校准 PBC-AUCROC（红线）", f"{n['auc_roc_pbc']:.4f}", f"{p['auc_roc_pbc']:.4f}", f"{p['auc_roc_pbc'] - n['auc_roc_pbc']:+.4f}"],
        ],
        col_widths_cm=[5.6, 3.2, 3.8, 3.0],
        alignments=[
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
    )

    add_pair_figures(
        doc,
        FIG_DIR / "图2a_MATLAB输出_NaiveANN_ROC曲线.png",
        "(a) Naive ANN 模型 ROC 曲线",
        FIG_DIR / "图2b_MATLAB输出_PBLANN_ROC曲线.png",
        "(b) PBL-ANN 模型 ROC 曲线",
        "图 2  MATLAB 输出的测试集 ROC 曲线对比（绿线为 PB，红线为 PBC）",
        each_width_cm=7.4,
    )

    add_single_figure(
        doc,
        FIG_DIR / "图3_测试集主要精度指标对比图.png",
        "图 3  Naive ANN 与 PBL-ANN 测试集主要精度指标对比",
        width_cm=13.4,
    )

    add_body_p(
        doc,
        f"结合表 1、图 2 和图 3 可以看出：首先，两个模型的整体排序区分能力都很理想，绿线（PB-AUC）分别为 {n['auc_roc_pb']:.4f} 和 {p['auc_roc_pb']:.4f}，曲线大幅向左上角凸起；经背景样本校准后的红线（PBC-AUC）进一步达到 {n['auc_roc_pbc']:.4f} 和 {p['auc_roc_pbc']:.4f}。因为 PBL 校准属于单调递增的概率映射，所以两幅 ROC 曲线的整体形态非常接近。",
    )
    add_body_p(
        doc,
        f"其次，PBL 校准的核心改进体现在默认 0.5 阈值的实际分类效果上（图 3）。在 Naive ANN 中，由于背景点里混有一部分潜在易涝像元却被当作无内涝点训练，模型输出的概率整体偏低：直接以 0.5 作为判定线时，召回率只有 {n['r_default']:.4f}（超过六成的真实内涝点被漏判），F-score 仅 {n['F_default']:.4f}。经 PBL 校准后，在同样的 0.5 阈值下，召回率几乎翻倍至 {p['r_default']:.4f}，精确率为 {p['p_default']:.4f}，F-score 大幅提升至 {p['F_default']:.4f}（净增 +{p['F_default'] - n['F_default']:.4f}），已经非常接近最优阈值下的最高水平（{p['F_best']:.4f}）。注：表 1 中 Naive ANN 在 0.5 阈值下的校准精确率为 {n['p_default']:.4f}（略超 1.0），这是 F3.m 统计估算公式在漏报多、误报极少时的常见边界波动。",
    )

    add_heading_2(doc, "3.3 全区预测概率分布图分析")
    add_body_p(
        doc,
        "图 4 为 MATLAB 运行结束后直接输出的两幅广州市全区预测概率分布图（class probability）。图中灰度越亮代表该网格预测的内涝发生概率越高，暗黑色为低概率区域或研究区外范围。",
    )

    add_pair_figures(
        doc,
        FIG_DIR / "图4a_MATLAB输出_NaiveANN_全区预测概率图.png",
        "(a) Naive ANN 全区预测概率图",
        FIG_DIR / "图4b_MATLAB输出_PBLANN_全区预测概率图.png",
        "(b) PBL-ANN 全区预测概率图",
        "图 4  MATLAB 输出的广州市全区预测内涝概率图（class probability）",
        each_width_cm=7.1,
    )

    add_body_p(
        doc,
        "从全区空间格局来看，两幅图展示的广州内涝高发区分布一致：高概率亮区主要集中在广州中南部的老城区和中心城区（越秀、荔湾、海珠、天河一带），并沿交通干道和城镇发展廊道向白云南部、黄埔、花都、番禺及增城南部城镇带延伸；北部从化、增城山地丘陵以及白云山等大面积绿地基本呈暗黑色，内涝概率极低。结合城乡规划视角，高概率片区正好对应地势低平、建设强度高、地表不透水硬化比例大且道路管网密集的建成区，遇强降雨时地表径流集中、排水压力大。",
    )
    add_body_p(
        doc,
        f"对比左右两幅概率图的明暗差异，可以直观验证表 1 的定量结果：左图（Naive ANN）整体偏暗，全市预测概率 ≥ 0.5 的区域仅占有效面积的 {n['pct_ge_05']:.2f}%（约 {n['area_ge_05_km2']:.2f} km²），概率均值仅 {n['prob_mean']:.4f}，对中心城区及近郊建成区的风险估计明显偏保守；右图（PBL-ANN）经校准后，中南部核心建成区与主要道路沿线的明亮片区显著增强且轮廓更清晰，预测概率 ≥ 0.5 的区域扩大到 {p['pct_ge_05']:.2f}%（约 {p['area_ge_05_km2']:.2f} km²），概率均值升至 {p['prob_mean']:.4f}，同时北部山地依然保持低风险暗色，高、低风险空间分异更加清晰。",
    )

    # =========================================================================
    # 四、实验小结
    # =========================================================================
    add_heading_1(doc, "四、实验小结")
    add_body_p(
        doc,
        f"本次实验在 MATLAB R2025b 中完整跑通了老师提供的 Naive ANN 与 PBL-ANN 两套广州市城市内涝建模代码。结果显示，利用 14 个地理环境因子与神经网络可以较好地刻画广州市 30 米分辨率的城市内涝易发性空间分布；在仅有历史积水正样本和随机背景样本的条件下，传统 Naive ANN 在默认 0.5 阈值下会明显低估真实风险（召回率仅 {n['r_default']:.4f}、F-score 为 {n['F_default']:.4f}），而 PBL 校准将默认阈值 F-score 提高至 {p['F_default']:.4f}（召回率升至 {p['r_default']:.4f}），并使全区高风险建成区的空间分布更加清晰。这类精细化内涝概率图件对城乡规划识别低洼易涝片区、开展海绵城市改造和排水防涝设施优化具有直观的辅助参考价值。",
    )

    out_docx = REPORT_DIR / "地理人工智能建模实验报告_广州市城市内涝易发性建模.docx"
    doc.save(str(out_docx))
    print(f"已生成基于官方 MATLAB R2025b 原生结果的 Word 实验报告：{out_docx} ({out_docx.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
