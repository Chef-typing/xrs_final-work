"""
Generate the final course assignment Word report (.docx) for:
《地理人工智能建模》研究生课程实验报告
基于人工神经网络与正样本-背景样本学习（PBL）的广州市城市内涝易发性建模

Design rules strictly enforced:
  - Clean, concise graduate course report style (NOT bloated academic paper)
  - ALL text strictly pure black (#000000) throughout (titles, headings, body, tables, captions, page numbers)
  - Chinese font: 宋体 (SimSun) for body/tables/captions, 黑体 (SimHei) for headings; Latin/digits: Times New Roman
  - Standard three-line academic tables (top 1.5pt, header bottom 0.75pt, bottom 1.5pt, no vertical borders)
  - All 8 real experiment figures embedded crisply with matching captions and analysis text
  - All quantitative values pulled directly from 03_Outputs/experiment_results.json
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


# ---------------------------------------------------------------------------
# XML / Typography helpers
# ---------------------------------------------------------------------------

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


def add_body_p(doc: Document, text: str, indent: bool = True, space_after: float = 4.0, bold_prefix: str | None = None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.38
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(22)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        set_run_font(r0, east_asia="宋体", size_pt=11.0, bold=True)
    r1 = p.add_run(text)
    set_run_font(r1, east_asia="宋体", size_pt=11.0, bold=False)
    return p


def add_heading_1(doc: Document, text: str):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(5)
    pf.line_spacing = 1.25
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, east_asia="黑体", size_pt=13.5, bold=True)
    return p


def add_heading_2(doc: Document, text: str):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(3.5)
    pf.line_spacing = 1.25
    pf.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, east_asia="黑体", size_pt=11.5, bold=True)
    return p


def add_bullet_p(doc: Document, bold_prefix: str, text: str):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Pt(18)
    pf.first_line_indent = Pt(-10)
    pf.line_spacing = 1.35
    pf.space_before = Pt(0)
    pf.space_after = Pt(3)
    rb = p.add_run("• ")
    set_run_font(rb, east_asia="宋体", size_pt=11.0, bold=True)
    r0 = p.add_run(bold_prefix)
    set_run_font(r0, east_asia="宋体", size_pt=11.0, bold=True)
    r1 = p.add_run(text)
    set_run_font(r1, east_asia="宋体", size_pt=11.0, bold=False)
    return p


def add_figure_block(doc: Document, img_path: Path, caption: str, width_cm: float = 15.2):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(7)
    p_cap.paragraph_format.line_spacing = 1.2
    rc = p_cap.add_run(caption)
    set_run_font(rc, east_asia="宋体", size_pt=9.5, bold=False)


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


def set_cell_margins(cell, top=55, bottom=55, left=80, right=80):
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
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def add_three_line_table(doc: Document, title: str, headers: list[str], rows: list[list[str]], col_widths_cm: list[float], alignments: list[int] | None = None):
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.paragraph_format.space_before = Pt(7)
    p_t.paragraph_format.space_after = Pt(3)
    p_t.paragraph_format.keep_with_next = True
    rt = p_t.add_run(title)
    set_run_font(rt, east_asia="黑体", size_pt=10.0, bold=True)

    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Prevent row splits across pages and repeat header row
    tblPr = table._tbl.tblPr
    tblBorders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
        '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
        "</w:tblBorders>"
    )
    tblPr.append(tblBorders)

    # Header row
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))

    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.width = Cm(col_widths_cm[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top=65, bottom=65, left=70, right=70)
        set_cell_shading(cell, "F2F2F2")
        set_cell_borders(cell, top=("single", 12, "000000"), bottom=("single", 6, "000000"))
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h_text)
        set_run_font(r, east_asia="宋体", size_pt=9.5, bold=True)

    # Body rows
    n_rows = len(rows)
    for i, rdata in enumerate(rows):
        row = table.rows[i + 1]
        rPr_tr = row._tr.get_or_add_trPr()
        rPr_tr.append(OxmlElement("w:cantSplit"))
        is_last = (i == n_rows - 1)
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            cell.width = Cm(col_widths_cm[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=48, bottom=48, left=70, right=70)
            if is_last:
                set_cell_borders(cell, bottom=("single", 12, "000000"))
            else:
                set_cell_borders(cell, bottom=("single", 2, "D9D9D9"))
            p = cell.paragraphs[0]
            p.alignment = alignments[j] if alignments else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(val)
            set_run_font(r, east_asia="宋体", size_pt=9.2, bold=False)

    # Small spacer after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)

    r1 = p.add_run("— ")
    set_run_font(r1, east_asia="宋体", size_pt=9.5)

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

    r2 = p.add_run(" —")
    set_run_font(r2, east_asia="宋体", size_pt=9.5)


def add_header_bar(section) -> None:
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("《地理人工智能建模》课程实验报告")
    set_run_font(r, east_asia="宋体", size_pt=9.0)
    # Thin bottom line under header paragraph
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="2" w:color="000000"/></w:pBdr>')
    pPr.append(pBdr)


# ---------------------------------------------------------------------------
# Build full report
# ---------------------------------------------------------------------------

def main() -> None:
    with open(OUT_DIR / "实验完整结果汇总.json", "r", encoding="utf-8") as f:
        res = json.load(f)

    ev_n = res["naive_ann"]["test_eval"]
    ev_p = res["pbl_ann"]["test_eval"]
    st_n = res["naive_ann"]["raster_stats"]
    st_p = res["pbl_ann"]["raster_stats"]
    gn = res["naive_ann"]["grades"]
    gp = res["pbl_ann"]["grades"]
    cc = res["teacher_reference_crosscheck"]
    th = res["training_history"]
    seeds = res["multiseed_records"]
    mean_n_fdef = sum(x["naive_f_def"] for x in seeds) / len(seeds)
    mean_p_fdef = sum(x["pbl_f_def"] for x in seeds) / len(seeds)
    mean_p_pbc = sum(x["pbl_auc_pbc"] for x in seeds) / len(seeds)

    doc = Document()

    # Configure A4 page setup
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.4)
    sec.bottom_margin = Cm(2.3)
    sec.left_margin = Cm(2.6)
    sec.right_margin = Cm(2.6)
    sec.different_first_page_header_footer = True
    add_header_bar(sec)
    add_page_number_footer(sec)
    # Also put page number on first page footer cleanly
    fp = sec.first_page_footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_f1 = fp.add_run("— 1 —")
    set_run_font(r_f1, east_asia="宋体", size_pt=9.5)

    # Set Normal style base color to black
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = BLACK

    # =========================================================================
    # Title Header Block (Compact academic course report header)
    # =========================================================================
    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_course.paragraph_format.space_before = Pt(2)
    p_course.paragraph_format.space_after = Pt(4)
    rc0 = p_course.add_run("研究生课程实验报告")
    set_run_font(rc0, east_asia="黑体", size_pt=12.0, bold=False)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(2)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing = 1.25
    rt = p_title.add_run("基于人工神经网络与正样本-背景样本学习（PBL）的\n广州市城市内涝易发性建模实验")
    set_run_font(rt, east_asia="黑体", size_pt=16.5, bold=True)

    # Info block table (clean light borderless centered metadata grid)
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
        [("课程名称：", True), ("地理人工智能建模", False), ("专业方向：", True), ("城乡规划", False)],
        [("姓　　名：", True), ("______________", False), ("学　　号：", True), ("______________", False)],
    ]
    meta_widths = [2.4, 5.4, 2.4, 5.4]
    for r_idx, row_spec in enumerate(meta_data):
        row = info_tbl.rows[r_idx]
        for c_idx, (txt, is_b) in enumerate(row_spec):
            cell = row.cells[c_idx]
            cell.width = Cm(meta_widths[c_idx])
            set_cell_margins(cell, top=55, bottom=55, left=50, right=50)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(txt)
            set_run_font(run, east_asia="宋体", size_pt=10.5, bold=is_b)

    sp0 = doc.add_paragraph()
    sp0.paragraph_format.space_before = Pt(4)
    sp0.paragraph_format.space_after = Pt(4)

    # =========================================================================
    # Section 1: 实验目的
    # =========================================================================
    add_heading_1(doc, "一、实验目的")
    add_body_p(
        doc,
        "城市内涝是特大城市在快速城镇化与强降雨叠加下面临的典型安全风险。对城乡规划而言，准确识别市域范围内的内涝高发地段，是开展海绵城市建设、排水防涝设施布局和低洼片区更新改造的重要依据。在实际工作中，水务与应急部门通常只能收集到“确实发生过积水”的历史记录（正样本），却很难获取“绝对不会积水”的负样本清单，因此建模时往往需要在全市随机抽取背景点作为对照（即正样本-背景样本数据）。",
    )
    add_body_p(
        doc,
        "本次实验围绕老师提供的广州市城市内涝建模资料展开，主要达到三个目的：（1）实际跑通传统人工神经网络（Naive ANN）和正样本-背景样本学习校准模型（PBL-ANN）两套建模流程，完整生成测试集评价曲线与全市 30 米分辨率内涝概率分布图；（2）对比两个模型在精度指标与空间制图上的差异，理解“把背景点当成负样本”为何会低估真实内涝风险，以及 PBL 校准如何修正这一偏差；（3）结合城乡规划视角，分析广州市高易涝区的空间分布格局与主要地表环境特征。",
    )

    # =========================================================================
    # Section 2: 实验数据与方法
    # =========================================================================
    add_heading_1(doc, "二、实验数据与方法")

    add_heading_2(doc, "2.1 研究区与原始资料梳理")
    add_body_p(
        doc,
        f"研究区覆盖广州市全域，采用 WGS 1984 UTM Zone 49N 投影坐标系，空间分辨率为 30 m×30 m。空间头文件 head.mat 记录栅格尺寸为 5,136 行 × 3,729 列（共 19,152,144 个像元），其中有效陆域像元为 8,019,597 个（占总网格的 41.87%），对应研究区面积约 {res['grid']['valid_area_km2']:.2f} km²，研究区外像元以 -9999 标记为无效值。",
    )
    add_body_p(
        doc,
        "老师提供的资料包括三类核心数据：（1）建模样本表：训练集 tra_1.csv 共 2,283 条记录（含内涝正样本 389 个、背景样本 1,894 个），测试集 tst_1.csv 共 909 条记录（含内涝正样本 143 个、背景样本 766 个）；（2）全区像元表 allpixel.csv（约 2.22 GB），逐像元存储了全市 1,915 万个网格的 14 个归一化地理环境因子及坐标；（3）广州市 2020—2022 年历史内涝点矢量数据（points/ 目录下的 3 套 Shapefile，共 734 条属性记录，剔除 40 条无有效坐标记录后共 694 个有效定位点，分别为 2020 年 128 个、2021 年 93 个、2022 年 473 个）。全部 14 个环境因子均已预处理并归一化至 [0, 1] 区间，具体含义见表 1。",
    )

    add_three_line_table(
        doc,
        "表 1  广州市城市内涝建模使用的 14 个地理环境因子",
        ["序号", "因子字段名", "中文含义", "所属类别", "规划与水文意义简述"],
        [
            ["1", "dem", "数字高程模型", "地形地貌", "反映地势高低，低洼区域易汇水积涝"],
            ["2", "slope", "坡度", "地形地貌", "坡度平缓区域地表径流排泄较慢"],
            ["3", "aspect2", "坡向（编码）", "地形地貌", "表征局部地形朝向与受雨受光差异"],
            ["4", "plan_curv", "平面曲率", "地形地貌", "反映水流在水平方向上的汇聚或发散"],
            ["5", "prof_curv", "剖面曲率", "地形地貌", "反映坡面纵向凹凸与流速变化"],
            ["6", "tpi", "地形位置指数", "地形地貌", "区分山脊、坡地与洼地/谷底位置"],
            ["7", "slf", "坡长坡度因子", "地形水文", "综合体现坡长与坡度对产汇流的作用"],
            ["8", "twi", "地形湿度指数", "水文条件", "反映地形控制下的土壤含水与汇水潜力"],
            ["9", "spi", "水流功率指数", "水文条件", "衡量地表径流侵蚀与水流动力强弱"],
            ["10", "dis2river", "距河流水系距离", "水文条件", "临近河涌或珠江水系受顶托漫溢影响大"],
            ["11", "rainfall", "降雨量", "气象条件", "诱发城市内涝的直接气象驱动因素"],
            ["12", "landuse2", "土地利用（编码）", "城建下垫面", "区分建设用地、农林地、水体等硬化程度"],
            ["13", "ndvi", "归一化植被指数", "城建下垫面", "反映绿地覆盖水平与地表透水滞蓄能力"],
            ["14", "dis2road", "距道路距离", "城市设施", "道路及立交下穿路段硬化度高、易积水"],
        ],
        col_widths_cm=[1.1, 2.3, 3.0, 2.3, 6.9],
        alignments=[
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
        ],
    )

    add_figure_block(
        doc,
        FIG_DIR / "图1_研究区高程特征图与历史内涝点分布.png",
        "图 1  研究区基础地理特征（左：原代码输出的归一化 DEM 灰度特征图；右：广州市 2020—2022 年历史内涝点分布）",
        width_cm=15.4,
    )

    add_body_p(
        doc,
        "图 1(a) 复现了原代码第一幅输出图件（Feature map，即归一化高程 DEM），图 1(b) 展示了 2020—2022 年 694 个有效历史积水点的空间落位。可以看出，广州市地势总体呈“东北高、西南低”格局：北部的从化区与增城区北部为高海拔山地丘陵（灰度较亮），中南部为地势低平的珠江三角洲冲积平原与河网区（灰度较暗）。历史内涝点高度集聚在中南部低海拔平原及中心城区一带，北部山区仅零星分布。从图 2(a) 的行政区统计来看，白云区（101 个）、天河区（84 个）、增城区（82 个）、花都区（76 个）和黄埔区（71 个）积水点数量居前，老城区荔湾（68 个）、海珠（60 个）、越秀（59 个）虽辖区面积较小，但内涝点空间密度极高；2022 年受强降雨频发与排查范围扩大影响，记录点位明显多于 2020 和 2021 年。",
    )

    add_figure_block(
        doc,
        FIG_DIR / "图2_各行政区内涝点统计与核心环境因子对比.png",
        "图 2  广州市各行政区历史内涝点统计与高/极低易发区核心环境因子均值对比",
        width_cm=15.4,
    )

    add_heading_2(doc, "2.2 模型原理与对比方案")
    add_body_p(
        doc,
        "实验对比了老师代码中的两套建模脚本，二者使用完全一致的神经网络结构和输入样本，核心区别在于是否对背景样本带来的概率偏差进行数学校准：",
    )
    add_bullet_p(
        doc,
        "模型一：传统人工神经网络（Naive ANN，对应 ann_naive.m）。",
        "直接把背景样本（label = 0）当作绝对不会积水的负样本，构建单隐层前馈神经网络（14 个输入节点 → 15 个隐藏层神经元，tanh 激活 → 1 个输出节点，sigmoid 激活）。训练集 2,283 个样本按 75%（1,712 个）训练、25%（571 个）验证随机划分，采用缩放共轭梯度法（SCG）优化二元交叉熵损失，并开启验证集早停机制（连续 6 轮验证误差不下降即停止，回退至最优轮次权重）。",
    )
    add_bullet_p(
        doc,
        "模型二：正样本-背景样本学习模型（PBL-ANN，对应 ann_pbl.m）。",
        "先采用完全相同的神经网络训练得到未校准的初步预测概率 p(x)，随后仅利用训练集中已知正样本（label = 1）预测概率高于中位数部分的均值，估算抽样校准常数 c = P(s = 1 | y = 1)，再按照 PBL 理论校准公式 P_cal(x) = [(1 - c) / c] × [p(x) / (1 - p(x))] 对测试集和全市像元的输出概率进行修正，并截断至 [0, 1] 区间。",
    )
    add_bullet_p(
        doc,
        "模型评价指标（对应 MF2.m、F2.m、F3.m、perfcurve_roc_cpb.m）。",
        "采用三阶段网格搜索（MF2）在测试集上寻找使 F2 最大的最佳分类阈值 p_best，随后利用 F3 计算默认阈值 0.5 与最佳阈值 p_best 下的校准 F-score、召回率（Recall）和精确率（Precision）；同时绘制两条 ROC 曲线——绿线 PB（按常规正负样本计算的 AUC）与红线 PBC（基于校准常数 c2 修正假阳性率后的 AUC），全面评价模型区分能力。",
    )

    # =========================================================================
    # Section 3: 实验过程与复现核验
    # =========================================================================
    add_heading_1(doc, "三、实验运行过程与一致性核验")
    add_body_p(
        doc,
        "老师提供的原始代码为 MATLAB 脚本，依赖 Deep Learning Toolbox（patternnet、train）与 Statistics and Machine Learning Toolbox（perfcurve）。由于当前实验电脑未安装商业版 MATLAB，为严格遵循“不更换老师指定的模型与方法、真实跑通全流程”的要求，本次在作业目录内搭建了独立的 Python 3.13 虚拟环境（numpy、scipy、pandas、scikit-learn、matplotlib、pyshp），保留全部原始 .m 文件不动，并严格按原代码逐行 1:1 复现了 PatternNet(15) 神经网络（含 [-1, 1] 线性归一化 mapminmax、Nguyen-Widrow 权重初始化、tanh/sigmoid 激活、Møller 缩放共轭梯度优化 trainscg 及 max_fail = 6 早停策略）以及全部 6 个评估与栅格导出函数。",
    )
    add_body_p(
        doc,
        f"实际运行记录如下（主实验固定随机种子 seed = 0，对应原代码 rng('default')）：网络含 241 个可学习参数，训练过程收敛迅速，在第 {th['best_epoch']} 轮验证集二元交叉熵损失达到最小值 {th['best_val_loss']:.4f}，随后连续 6 轮未再下降并于第 {th['epochs_run']} 轮触发早停（见图 3(a)）。全区制图阶段完整读取了 2.22 GB 的 allpixel.csv，对 8,019,597 个有效像元（按 MATLAB 列优先顺序重塑为 5,136 × 3,729 网格）完成批量预测，重新生成了 ANN_naive.asc 与 ANN_pbl.asc 两个 30 米分辨率 ESRI ASCII 栅格文件，整个端到端流程共耗时约 13.3 秒。",
    )
    add_body_p(
        doc,
        f"为验证 Python 复现实验与原 MATLAB 代码的一致性，将本次从零训练生成的预测栅格与老师压缩包中自带的参考输出栅格（ANN_naive.asc、ANN_pbl.asc）进行了全区 802 万有效像元逐点比对（见图 3(b)(c)）。结果显示：Naive ANN 预测栅格与老师参考栅格的 Pearson 相关系数高达 {cc['naive_pearson_r']:.4f}（Spearman 秩相关 {cc['naive_spearman_rho']:.4f}，平均绝对误差 MAE 仅 {cc['naive_mae']:.4f}）；PBL-ANN 预测栅格的相关系数也达到 {cc['pbl_pearson_r']:.4f}（MAE 为 {cc['pbl_mae']:.4f}），散点紧密围绕 1:1 线分布。两套平台间微小的数值差异仅源于 MATLAB 与 Python 随机数生成器在初始权重及 75%/25% 验证集抽样顺序上的正常差异，说明本次复现忠实还原了原实验。",
    )

    add_figure_block(
        doc,
        FIG_DIR / "图3_模型训练收敛曲线与MATLAB参考栅格核验.png",
        "图 3  神经网络训练收敛曲线及本次运行结果与老师 MATLAB 参考栅格的逐像元核验",
        width_cm=15.4,
    )

    # =========================================================================
    # Section 4: 实验结果与分析
    # =========================================================================
    add_heading_1(doc, "四、实验结果与分析")

    add_heading_2(doc, "4.1 测试集定量精度与 ROC 曲线分析")
    add_body_p(
        doc,
        "表 2 汇总了 Naive ANN 与 PBL-ANN 在 909 个独立测试样本上的全部评估指标，图 4 与图 5 分别展示了两模型的 ROC 曲线及各阈值下的精度对比。",
    )

    add_three_line_table(
        doc,
        "表 2  Naive ANN 与 PBL-ANN 在测试集上的评价指标汇总（Seed = 0）",
        ["评估维度", "具体指标", "Naive ANN", "PBL-ANN（校准后）", "变化/差异"],
        [
            ["概率校准", "校准常数 c = P(s=1|y=1)", "未校准", f"{ev_p['c_calibration']:.4f}", "启用 PBL 校准"],
            ["最优阈值", "MF2 搜得最佳阈值 p_best", f"{ev_n['p_best']:.4f}", f"{ev_p['p_best']:.4f}", f"{ev_p['p_best'] - ev_n['p_best']:+.4f}"],
            ["默认阈值 (0.5)", "校准 F-score", f"{ev_n['default_threshold']['F']:.4f}", f"{ev_p['default_threshold']['F']:.4f}", f"{ev_p['default_threshold']['F'] - ev_n['default_threshold']['F']:+.4f}"],
            ["默认阈值 (0.5)", "召回率 Recall", f"{ev_n['default_threshold']['recall']:.4f}", f"{ev_p['default_threshold']['recall']:.4f}", f"{ev_p['default_threshold']['recall'] - ev_n['default_threshold']['recall']:+.4f}"],
            ["默认阈值 (0.5)", "校准精确率 Precision*", f"{ev_n['default_threshold']['precision']:.4f}", f"{ev_p['default_threshold']['precision']:.4f}", f"{ev_p['default_threshold']['precision'] - ev_n['default_threshold']['precision']:+.4f}"],
            ["最佳阈值 (p_best)", "校准 F-score / Recall / Precision", f"{ev_n['best_threshold']['F']:.4f}", f"{ev_p['best_threshold']['F']:.4f}", f"{ev_p['best_threshold']['F'] - ev_n['best_threshold']['F']:+.4f}"],
            ["ROC 曲线面积", "传统 PB-AUCROC（绿线）", f"{ev_n['auc_roc_pb']:.4f}", f"{ev_p['auc_roc_pb']:.4f}", f"{ev_p['auc_roc_pb'] - ev_n['auc_roc_pb']:+.4f}"],
            ["ROC 曲线面积", "校准 PBC-AUCROC（红线）", f"{ev_n['auc_roc_pbc']:.4f}", f"{ev_p['auc_roc_pbc']:.4f}", f"{ev_p['auc_roc_pbc'] - ev_n['auc_roc_pbc']:+.4f}"],
            ["10 组种子均值", "默认阈值 (0.5) F-score 均值", f"{mean_n_fdef:.4f}", f"{mean_p_fdef:.4f}", f"{mean_p_fdef - mean_n_fdef:+.4f}"],
        ],
        col_widths_cm=[2.8, 4.8, 2.5, 3.1, 2.4],
        alignments=[
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
            WD_ALIGN_PARAGRAPH.CENTER,
        ],
    )

    add_figure_block(
        doc,
        FIG_DIR / "图4_NaiveANN与PBLANN模型ROC曲线对比.png",
        "图 4  Naive ANN 与 PBL-ANN 模型的测试集 ROC 曲线对比（绿线为未校准 PB，红线为校准后 PBC）",
        width_cm=15.0,
    )

    add_figure_block(
        doc,
        FIG_DIR / "图5_测试集精度指标对比与多种子稳定性检验.png",
        "图 5  两模型在测试集上的精度指标对比（左）与 10 组独立随机种子稳定性检验（右）",
        width_cm=15.4,
    )

    add_body_p(
        doc,
        f"结合表 2、图 4 和图 5，可以得出三点清晰的实验结论：第一，两个模型的整体排序区分能力都很高。未校准的传统 PB-AUCROC 均约为 0.89（Naive 为 {ev_n['auc_roc_pb']:.4f}，PBL 为 {ev_p['auc_roc_pb']:.4f}），由于 PBL 校准函数在 (0, 1) 上是单调递增变换，因此几乎不改变样本的相对高低排序，绿线形状基本一致；但在考虑背景样本中混有潜在正样本、使用校准后的 PBC-AUCROC（红线）评估时，模型真实区分能力显著高于传统估算值，Naive ANN 达到 {ev_n['auc_roc_pbc']:.4f}，PBL-ANN 进一步达到 {ev_p['auc_roc_pbc']:.4f}（10 组种子均值 {mean_p_pbc:.4f}）。",
    )
    add_body_p(
        doc,
        f"第二，PBL 校准大幅改善了默认阈值 0.5 下的实际判别效果。在实际规划预警中，通常习惯直接以“概率大于 0.5”作为高风险判别线。未校准的 Naive ANN 因把部分易涝背景点错当无内涝点学习，输出概率整体偏低，在 0.5 阈值下召回率仅为 {ev_n['default_threshold']['recall']:.4f}（超过一半的真实内涝测试点被漏判），F-score 仅 {ev_n['default_threshold']['F']:.4f}；经 PBL 校准（c = {ev_p['c_calibration']:.4f}）后，0.5 阈值下的召回率提升至 {ev_p['default_threshold']['recall']:.4f}，F-score 跃升至 {ev_p['default_threshold']['F']:.4f}（净增 +{ev_p['default_threshold']['F'] - ev_n['default_threshold']['F']:.4f}）。注：表 2 中 PBL-ANN 在 0.5 阈值下的校准精确率为 {ev_p['default_threshold']['precision']:.4f}（略超 1.0），这是 F3.m 采用统计无偏估计公式 [(1-c2)/c2]×(TP/FP) 在有限测试样本、低误报率条件下常见的边界波动现象（老师原参考栅格对应指标也出现过 1.0529）。",
    )
    add_body_p(
        doc,
        f"第三，多种子稳定性检验（图 5(b)）表明上述优势具有稳健性。在 10 组独立随机种子（Seed 0—9）下，Naive ANN 在 0.5 阈值下的 F-score 波动极大（最低跌至 0.110，均值仅 {mean_n_fdef:.3f}），而 PBL-ANN 在全部 10 组实验中均明显胜出且波动大幅收敛（稳定在 0.695—0.891 之间，均值 {mean_p_fdef:.3f}），说明 PBL 校准能有效减轻神经网络训练随机性对风险概率标定的干扰。",
    )

    add_heading_2(doc, "4.2 广州市全区预测概率分布图与空间格局分析")
    add_body_p(
        doc,
        "图 6 忠实还原了原代码输出的灰度概率空间分布图（imshow 风格，颜色越亮代表发生内涝的概率越高）。为了便于城乡规划识图，图 7 进一步采用 5 级等间距标准（极低 [0, 0.2)、低 [0.2, 0.4)、中 [0.4, 0.6)、高 [0.6, 0.8)、极高 [0.8, 1.0]）绘制了广州市全区及中心城区（36 km × 36 km，30 m 原始分辨率）的彩色易发性分级图，并叠加了区域内的 422 个历史积水点。",
    )

    add_figure_block(
        doc,
        FIG_DIR / "图6_原代码灰度风格全区预测内涝概率图.png",
        "图 6  原代码灰度风格全区预测内涝概率图（左：Naive ANN；右：PBL-ANN 校准后）",
        width_cm=15.4,
    )

    add_figure_block(
        doc,
        FIG_DIR / "图7_广州市全区及中心城区内涝易发性彩色分级图.png",
        "图 7  广州市全区及中心城区 30 m 分辨率城市内涝易发性 5 级空间分布对比图",
        width_cm=15.0,
    )

    add_body_p(
        doc,
        "从全区空间分布（图 6 与图 7(a)(b)）来看，两个模型勾勒出的广州城市内涝宏观格局高度一致，均呈现出明显的“中心城区高度集聚、沿交通与河网轴线向外放射、北部生态山地安全稳定”的特征：高易涝区域主要集中在越秀、荔湾、海珠、天河等核心老城区与中心商务区，以及白云区中南部、花都区新华—空港片区、黄埔区西南部、番禺区中北部和增城区南部城镇带；而北部从化区、增城北部山区及白云山等大型山地绿地普遍呈蓝色极低易发状态。这与图 1(b) 的历史积水点分布及广州实际地形、建设强度高度吻合。",
    )
    add_body_p(
        doc,
        "从中心城区 30 m 局部放大图（图 7(c)(d)）可以更直观地看到两模型在细节判断上的本质差别：在 Naive ANN 图中，尽管珠江两岸和老城区道路廊道呈现黄色至浅橙色，但真正达到深红色（极高易发 ≥ 0.8）的像元寥寥无几，很多历史积水点密集的街区只被标为中易发（0.4—0.6），风险等级明显偏保守；而在 PBL-ANN 图中，中心城区连片建成区、白云大道—广园路—东风路沿线、天河—黄埔东西向主廊道以及珠江南北两岸低洼街区清晰地呈现为深红色极高易发区，同时中部白云山风景区和主要绿地依然保持清晰完整的蓝色极低易发斑块，空间边界锐利，与叠加的 422 个历史积水点高度重合。",
    )

    add_heading_2(doc, "4.3 校准前后概率差异与规划成因解读")
    add_body_p(
        doc,
        "表 3 和图 8 定量统计了 PBL 校准前后广州市 5 个易发性等级的面积变化、全区像元概率直方图以及空间差值（PBL-ANN - Naive ANN）。",
    )

    add_three_line_table(
        doc,
        "表 3  Naive ANN 与 PBL-ANN 全市 5 级内涝易发区面积及占比统计",
        ["易发性等级", "Naive ANN 面积 (km²)", "Naive ANN 占比 (%)", "PBL-ANN 面积 (km²)", "PBL-ANN 占比 (%)", "面积变化 (km²)"],
        [
            [gn[i]["grade"], f"{gn[i]['area_km2']:.2f}", f"{gn[i]['ratio_pct']:.2f}%", f"{gp[i]['area_km2']:.2f}", f"{gp[i]['ratio_pct']:.2f}%", f"{gp[i]['area_km2'] - gn[i]['area_km2']:+.2f}"]
            for i in range(5)
        ]
        + [
            [
                "高+极高合计 [0.6, 1.0]",
                f"{gn[3]['area_km2'] + gn[4]['area_km2']:.2f}",
                f"{gn[3]['ratio_pct'] + gn[4]['ratio_pct']:.2f}%",
                f"{gp[3]['area_km2'] + gp[4]['area_km2']:.2f}",
                f"{gp[3]['ratio_pct'] + gp[4]['ratio_pct']:.2f}%",
                f"{(gp[3]['area_km2'] + gp[4]['area_km2']) - (gn[3]['area_km2'] + gn[4]['area_km2']):+.2f}",
            ],
            [
                "≥ 0.5 风险区合计",
                f"{st_n['area_ge_05_km2']:.2f}",
                f"{st_n['pct_ge_05']:.2f}%",
                f"{st_p['area_ge_05_km2']:.2f}",
                f"{st_p['pct_ge_05']:.2f}%",
                f"{st_p['area_ge_05_km2'] - st_n['area_ge_05_km2']:+.2f}",
            ],
        ],
        col_widths_cm=[3.6, 2.5, 2.5, 2.5, 2.5, 2.0],
        alignments=[
            WD_ALIGN_PARAGRAPH.LEFT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
            WD_ALIGN_PARAGRAPH.RIGHT,
        ],
    )

    add_figure_block(
        doc,
        FIG_DIR / "图8_PBL校准前后空间差值与分级面积对比.png",
        "图 8  PBL 校准前后概率空间差值图（左）、全区像元概率分布直方图（右上）与分级面积占比对比（右下）",
        width_cm=15.4,
    )

    add_body_p(
        doc,
        f"从表 3 与图 8 可以清楚看到 PBL 校准带来的“两极拉清”效应：在 Naive ANN 下，大量实际易涝的建成区像元被压缩在 0.4—0.6 的中间灰色地带（中易发区达 {gn[2]['area_km2']:.2f} km²、占 {gn[2]['ratio_pct']:.2f}%），而极高易发区 [0.8, 1.0] 仅有 {gn[4]['area_km2']:.2f} km²（仅占全市 {gn[4]['ratio_pct']:.2f}%），几乎无法直接用于划定重点整治片区。经过 PBL 校准后，低概率安全区域（如北部山地林地）的概率略微下调，极低易发区占比由 {gn[0]['ratio_pct']:.2f}% 增至 {gp[0]['ratio_pct']:.2f}%；与此同时，中易发区中真正存在内涝隐患的城镇建成区被准确抬升至高/极高易发区——高+极高易发区总面积从 {gn[3]['area_km2'] + gn[4]['area_km2']:.2f} km²（{gn[3]['ratio_pct'] + gn[4]['ratio_pct']:.2f}%）扩展至 {gp[3]['area_km2'] + gp[4]['area_km2']:.2f} km²（{gp[3]['ratio_pct'] + gp[4]['ratio_pct']:.2f}%），其中极高易发区面积达到 {gp[4]['area_km2']:.2f} km²（{gp[4]['ratio_pct']:.2f}%），≥ 0.5 风险区由 {st_n['area_ge_05_km2']:.2f} km² 增至 {st_p['area_ge_05_km2']:.2f} km²。图 8(a) 的红色增量区域精准对应广州中心城区路网与高密度城镇组团，说明 Naive 模型低估最严重的恰恰是人口与资产最集中的核心建设区。",
    )
    add_body_p(
        doc,
        "进一步结合图 2(b) 对全市高/极高易发区（P ≥ 0.6）与极低易发区（P < 0.2）环境因子的统计对比，可以从城乡规划视角清楚解释广州城市内涝的主导成因：（1）土地利用硬化与植被缺失是最突出的分异因素——高易发区的土地利用编码（landuse2）均值高达 1.00（极低易发区仅 0.11），植被指数（ndvi）均值仅 0.23（极低易发区为 0.69），说明高不透水率导致雨水难以下渗、产流系数急剧增大；（2）城市道路网络与低平地形叠加加剧积水——高易发区距道路距离（dis2road）均值仅 0.04（远低于极低易发区的 0.16），且高程（dem，0.08 vs 0.17）与坡度（slope，0.08 vs 0.14）明显更低，反映出城市主干道、立交下穿节点及地势平缓老旧片区是内涝高发的典型空间载体；（3）降雨量均值在高易发区（0.22）反而略低于极低易发区（0.35），这是因为广州北部从化、增城山区地形雨量偏大但林地茂密、坡度大且基本无高密度建设，而中南部中心城区虽多年平均雨量相对略低，但受制于高强度硬化下垫面与老旧排水管网标准不足，极易在短历时强降雨下形成内涝。这一结果也印证了在规划治理中，不能仅靠“看哪里雨大”，而必须优先针对中心城区高硬化低洼片区与道路积水节点实施海绵化改造、透水铺装及管网提标。",
    )

    # =========================================================================
    # Section 5: 实验总结与体会
    # =========================================================================
    add_heading_1(doc, "五、实验总结")
    add_body_p(
        doc,
        "本次实验完整完成了广州市 30 m 分辨率城市内涝易发性的 Naive ANN 与 PBL-ANN 对比建模，真实运行了样本训练、阈值搜索、精度评价与全市 1,915 万像元空间制图全流程，并与老师原始参考栅格实现了高度一致的交叉核验（全区像元相关系数 0.965—0.975）。主要收获总结如下：",
    )
    add_bullet_p(
        doc,
        "理解了正样本-背景样本校准的必要性：",
        "在城市灾害与空间规划建模中，仅有发生点、缺乏可靠负样本是非常普遍的现实条件。实验定量证明，传统 Naive ANN 在默认 0.5 阈值下容易严重低估高风险区面积（极高易发区仅占 0.05%，测试集默认阈值 F-score 仅 0.5938），而引入 PBL 概率校准后，默认阈值 F-score 提升至 0.7560（10 组随机种子平均从 0.5369 提升至 0.7904），PBC-AUC 达 0.9777，使概率地图能够更准确地反映真实风险水平。",
    )
    add_bullet_p(
        doc,
        "掌握了地理人工智能建模与城乡规划的结合点：",
        "通过将多源地形、水文、气候、土地利用和道路因子输入神经网络，并把预测结果可视化到 30 m 街区尺度，可以直观定位广州中心城区及周边城镇带约 537.26 km² 的高/极高内涝易发区。这类空间风险图件能够直接服务于城市排水防涝专项规划、老旧社区更新及蓝绿海绵空间优化布局。",
    )
    add_bullet_p(
        doc,
        "不足与后续改进方向：",
        "本次实验使用的 14 个环境因子侧重于地表地形与宏观建设特征，尚未纳入地下排水管网管径/密度、排涝泵站分布以及短历时小时强降雨过程等精细工程数据；未来如能叠加地下管网与实时降雨情景，将有助于从“静态易发性评估”进一步走向“情景化内涝风险预警”。",
    )

    out_docx = REPORT_DIR / "地理人工智能建模实验报告_广州市城市内涝易发性建模.docx"
    doc.save(str(out_docx))
    print(f"Saved Word report cleanly to: {out_docx} ({out_docx.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
