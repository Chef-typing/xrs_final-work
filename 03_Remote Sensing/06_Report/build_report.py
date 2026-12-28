from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

base = Path(__file__).resolve().parents[1]
doc = Document()
doc.core_properties.author = ''
doc.core_properties.title = '长沙市植被覆盖度时空变化及趋势分析（2000—2022年）'
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.top_margin, section.bottom_margin = Cm(1.9), Cm(1.7)
section.left_margin = section.right_margin = Cm(2.25)
for name, size in [('Normal', 11), ('Title', 19), ('Heading 1', 14), ('Heading 2', 11.5), ('Caption', 9)]:
    style = doc.styles[name]
    style.font.name = 'Noto Sans CJK SC'
    style.font.size = Pt(size)
    style.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), 'Noto Sans CJK SC')
    style.font.color.rgb = RGBColor.from_string('26382F' if name != 'Normal' else '1D2520')
    style.paragraph_format.space_after = Pt(6)
    style.paragraph_format.line_spacing = 1.16
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)

def p(text):
    doc.add_paragraph(text)

def h(text, level=1):
    doc.add_heading(text, level)

def caption(text):
    doc.add_paragraph(text, 'Caption').alignment = WD_ALIGN_PARAGRAPH.CENTER

def picture(file, width):
    doc.add_picture(str(base / '04_Figures' / file), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

def table(rows):
    t = doc.add_table(rows=0, cols=len(rows[0]))
    t.style = 'Light Shading Accent 3'
    for index, row in enumerate(rows):
        for cell, value in zip(t.add_row().cells, row):
            cell.text = str(value)
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(3)
                for run in para.runs:
                    run.font.size = Pt(9.5)
                    run.bold = index == 0
    return t

doc.add_paragraph('现代遥感技术与应用 · 时序遥感数据应用分析')
doc.add_heading('长沙市植被覆盖度时空变化及趋势分析\n（2000—2022年）', 0)
h('1  研究背景与目标')
p('市域平均植被指标可以反映长期变化，但不能定位局部退化。长沙市中部建成区与东部山地之间的覆盖差异，为比较市域趋势和局地变化提供了研究场景。已有研究用 NDVI 像元二分模型开展城市植被覆盖监测[1]。本实验沿用原研究完整的23年成果，回答市域年度指标如何变化、五级覆盖度呈现何种格局，以及改善与退化各占多大比例。')
h('2  研究区、数据与技术路线')
p('研究范围为湖南省东北部的长沙市行政区域（图1）。原研究记载，采用2023年行政边界进行掩膜裁剪，影像来自地理空间数据云，标称产品为 Terra MOD13Q1。产品目录给出的原生规格为16日合成、250 m[2]。原稿写作1000 m，现有材料不足以确认实际输入产品或是否重采样。')
picture('研究区位置.jpg', 8.4)
caption('图1  长沙市研究区位置（原论文图1）')
table([['环节', '技术路线'], ['原研究', 'MODIS NDVI → 掩膜与年度统计 → FVC估算、分级制图与像元斜率分类'],
       ['本次实验', '核对原图和表格 → 年度图读与拟合、面积口径核对 → 时空综合解读']])
caption('图2  原研究处理流程与本次实验复核路线')
doc.add_page_break()

h('3  研究方法与覆盖度格局')
p('NDVI = (ρ近红外 − ρ红) / (ρ近红外 + ρ红)。原研究用像元二分模型估计地表植被覆盖比例，FVC = (NDVI − NDVIs) / (NDVIv − NDVIs)，并记载以累计频率0.5%与99.5%的NDVI为裸土和纯植被端元，思路与文献[1]一致。端元是否逐年计算、有效像元规则、年度合成顺序和异常值截断方式待核实。')
p('原方法按年份对单像元年度NDVI作最小二乘拟合，以斜率 β = Σ[(t − t̄)(y − ȳ)] / Σ(t − t̄)² 分级。七级分类的界值为 −0.010、−0.005、−0.001、0.001、0.005、0.010。类别由方向和幅度定义，边界归属和显著性检验均无可核验记录。')
table([['覆盖等级', 'FVC区间', '面积（km²）', '占比（%）'],
       ['低', '<30%', '263.49', '2.23'], ['中低', '[30%, 45%)', '444.17', '3.76'],
       ['中', '[45%, 60%)', '810.43', '6.87'], ['中高', '[60%, 75%)', '5128.40', '43.44'],
       ['高', '≥75%', '5158.08', '43.70']])
caption('表1  原论文覆盖等级面积复核。面积表统计期未标注。')
maps = doc.add_table(rows=1, cols=2)
for cell, year in zip(maps.rows[0].cells, [2000, 2011]):
    para = cell.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.add_run().add_picture(str(base / '04_Figures' / f'FVC_{year}.jpg'), width=Cm(7.7))
picture('FVC_2022.jpg', 7.7)
caption('图3  2000、2011与2022年FVC分级（复用原图，五级阈值见表1）')
p('三期图均显示东部植被覆盖总体较高，中部低值较集中。原面积表中高与高覆盖合计87.14%，高覆盖比中高覆盖多29.67 km²。面积表只能描述该表对应的覆盖结构，三期地图用于定性对照。')
doc.add_page_break()

h('4  年度变化与阶段对照')
p('工作簿未保存年度NDVI或FVC均值。本实验以原散点图轴刻度标定坐标，每年提取一个散点中心，并对两组23个近似读数分别进行描述性最小二乘拟合。按2000—2010年与2011—2022年作等权分段对照，分段只用于概括前后期差异。')
picture('年度变化_图读近似.png', 16)
caption('图4  原年度散点图数字化读数与线性拟合。指标均为无量纲。')
table([['指标', '2000', '2022', '前段均值', '后段均值', '斜率/年', 'R²'],
       ['NDVI', '0.737', '0.757', '0.734', '0.744', '+0.0013', '0.37'],
       ['FVC', '0.733', '0.717', '0.719', '0.703', '−0.0007', '0.05']])
caption('表2  年度指标图读结果。均值及拟合使用未舍入的读数。')
p('NDVI首尾约增加0.020，最低点在2003年（约0.703），最高点在2020年（约0.768）。后段均值较高，年际低值与波动仍然存在。FVC首尾约减少0.016，范围约0.668—0.753。FVC后段均值约低1.54个百分点，线性模型只解释约5%的年度波动，降势宜视为描述性特征。')
p('读数受制图精度限制，纵轴每个图像像素约对应0.0003—0.0004。分段结果不作为突变检验，拟合也不用于显著性推断。原图采用二次拟合，本次以线性斜率作统一对照。')
doc.add_page_break()

h('5  像元趋势的面积构成与空间分布')
p('将原趋势表七类面积除以表内合计，按退化、基本不变和改善归并。另将Excel中1,684个面按 gridcode 汇总。Shape_Area与AREA分别归一化后，三类排序与原趋势表一致，但绝对面积字段口径有差异，因此沿用原图表明确标为km²的数值。')
picture('原趋势空间图.jpg', 13)
caption('图5  原论文植被变化趋势空间图（原方法以年度NDVI斜率分类）')
picture('趋势七类面积占比.png', 13)
caption('图6  七级趋势面积占比（以原趋势表分级面积为分母）')
p('改善约8118.74 km²（68.83%），基本不变约1999.36 km²（16.95%），退化约1676.79 km²（14.22%）。轻度改善占全表面积66.87%，主导改善构成。原图中退化斑块在中部较集中，改善区域分布较广。')
p('趋势面积统计的是像元NDVI斜率落入各区间的面积，年度FVC描述的是全市均值及其时间变化。按方向分组的面积占比较大，并不能说明变化幅度加权后的市域FVC均值上升。')
doc.add_page_break()

h('6  结论、规划启示与不足')
p('（1）长沙市FVC分级图呈现东部较高、中部低值较集中格局。原论文面积表以高与中高覆盖为主，两者合计87.14%，该表统计年月有待核实。')
p('（2）2000—2022年图读NDVI总体上升，图读FVC呈弱下降拟合且年际波动较大。像元斜率分区主要表现为轻度改善，改善与退化面积分别约占68.83%与14.22%。')
p('（3）在国土空间生态评价中，可将东部连续高覆盖斑块作为生态空间连通性核查对象，并优先核查中部低覆盖与退化斑块是否重叠，再结合高分辨率影像、地类资料和现场调查判断保护或修复需求。当前资料不足以量化建设活动、人口变化、气候或管理措施的贡献。')
p('本实验保留2000—2022年既有成果，缺少原始影像、质量控制记录、端元序列、原始年度数表和逐年等级面积。后续应优先核验原产品版本、像元大小和面积投影口径，并结合一致的年际端元规则、边界及辅助数据验证变化。趋势图的退化分区不能作为退化逐年外扩的证据。')
h('参考文献')
p('[1] 李培先, 郑江华, 刘萍. 2000—2014年乌鲁木齐市植被覆盖度时空变化分析[J]. 林业资源管理, 2016(4): 88-95. DOI:10.13466/j.cnki.lyzygl.2016.04.017.')
p('[2] GOOGLE EARTH ENGINE. MOD13Q1.061 Terra Vegetation Indices 16-Day Global 250m[DB/OL]. [2026-12-28]. https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1.')
p('文献核验说明：文献[1]核对上传刊版，文献[2]核对维护方公开目录源码。当前网络未能访问所需学术数据库和出版站点，2025—2026年研究暂未纳入。')
h('AI使用说明')
p('本人提供并完成本科阶段的长沙市遥感研究和原成果，确定本课程实验选题与范围。AI读取和核对资料，提取原图近似读数，复算表格，制作统计图，整理引用并起草、排版与检查报告。本次使用既有地图和数据，未重做遥感反演、分类或逐像元斜率计算。')
doc.save(base / '06_Report' / '最终实验报告.docx')
