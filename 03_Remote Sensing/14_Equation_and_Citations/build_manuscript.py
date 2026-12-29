from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

base = Path(__file__).resolve().parent
doc = Document()
doc.core_properties.author = ''
doc.core_properties.title = '2000—2022年长沙市植被覆盖度时空格局及变化趋势'
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.top_margin = Cm(1.50)
section.bottom_margin = Cm(1.40)
section.left_margin = section.right_margin = Cm(1.65)
for name, size in [('Normal', 10.5), ('Title', 16), ('Heading 1', 11.5), ('Heading 2', 11), ('Caption', 9)]:
    style = doc.styles[name]
    style.font.name = 'Noto Serif CJK SC' if name == 'Normal' else 'Noto Sans CJK SC'
    style.font.size = Pt(size)
    style.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), style.font.name)
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1.0
header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = header.add_run('长沙市植被覆盖度时空格局及变化趋势')
run.font.size = Pt(8)
run.font.color.rgb = RGBColor(0, 0, 0)
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)

def p(text, indent=True):
    para = doc.add_paragraph(text)
    if indent:
        para.paragraph_format.first_line_indent = Cm(.72)
    return para

def h(text, level=1):
    doc.add_heading(text, level)

def caption(text):
    cap = doc.add_paragraph(text, 'Caption')
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.keep_with_next = text.startswith('表')
    return cap

def img(source, width):
    doc.add_picture(str(source), width=Cm(width))
    para = doc.paragraphs[-1]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(0)
    para.paragraph_format.keep_with_next = True

def math_run(text, upright=False):
    run = OxmlElement('m:r')
    if upright:
        props = OxmlElement('m:rPr')
        style = OxmlElement('m:sty')
        style.set(qn('m:val'), 'p')
        props.append(style)
        run.append(props)
    value = OxmlElement('m:t')
    value.text = text
    run.append(value)
    return run

def subscript(symbol, suffix, upright=False):
    item = OxmlElement('m:sSub')
    base_item = OxmlElement('m:e')
    base_item.append(math_run(symbol, upright))
    suffix_item = OxmlElement('m:sub')
    suffix_item.append(math_run(suffix, True))
    item.extend([base_item, suffix_item])
    return item

def equation(symbol, numerator, denominator, number):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.keep_with_next = False
    stops = paragraph.paragraph_format.tab_stops
    width = section.page_width - section.left_margin - section.right_margin
    stops.add_tab_stop(width // 2, WD_TAB_ALIGNMENT.CENTER)
    stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
    paragraph.add_run('\t')
    expression = OxmlElement('m:oMath')
    expression.append(math_run(symbol + ' = ', True))
    fraction = OxmlElement('m:f')
    for name, terms in [('num', numerator), ('den', denominator)]:
        part = OxmlElement('m:' + name)
        part.extend(terms)
        fraction.append(part)
    expression.append(fraction)
    paragraph._p.append(expression)
    paragraph.add_run(f'\t（{number}）')

def border(container, side, size=None):
    element = OxmlElement(f'w:{side}')
    element.set(qn('w:val'), 'single' if size else 'nil')
    if size:
        element.set(qn('w:sz'), str(size))
        element.set(qn('w:color'), '000000')
    container.append(element)

def table(rows):
    t = doc.add_table(rows=0, cols=len(rows[0]))
    borders = OxmlElement('w:tblBorders')
    for side, size in [('top', 9), ('left', None), ('bottom', 9),
                       ('right', None), ('insideH', None), ('insideV', None)]:
        border(borders, side, size)
    t._tbl.tblPr.append(borders)
    for i, row in enumerate(rows):
        for cell, value in zip(t.add_row().cells, row):
            cell.text = str(value)
            if i == 0:
                header_rule = OxmlElement('w:tcBorders')
                border(header_rule, 'bottom', 5)
                cell._tc.get_or_add_tcPr().append(header_rule)
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                para.paragraph_format.space_before = Pt(0)
                para.paragraph_format.space_after = Pt(0)
                para.paragraph_format.keep_with_next = i < len(rows) - 1
                for run in para.runs:
                    run.font.size = Pt(10)
                    run.font.color.rgb = RGBColor(0, 0, 0)
                    run.bold = i == 0

earlier_figures = base.parent / '09_Bright_Edition' / 'figures'
local_figures = base / 'figures'

title = doc.add_heading('2000—2022年长沙市植被覆盖度时空格局及变化趋势', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p('摘要  市域植被指标的年际变化可能掩盖局地退化。基于长沙市2000—2022年MODIS归一化植被指数（NDVI）与植被覆盖度（FVC）资料，本文由年度散点图读取市域均值，比较两类指标的年际变化，并结合FVC分级图、NDVI像元趋势图及分区面积统计分析空间格局。典型年份均呈现东部较高、中部低值较集中的覆盖格局。市域NDVI的线性斜率约为+0.0013/年，FVC约为−0.0007/年，后者决定系数仅为0.05。按像元NDVI斜率分级，改善、基本不变和退化面积分别占68.83%、16.95%和14.22%，其中改善以轻度为主。市域FVC的弱下降与大部分像元的NDVI正趋势可以并存。解读市域生态变化时，应同时考虑指标含义、变化幅度与空间分布。', False)
p('关键词  长沙市；植被覆盖度；归一化植被指数；年度距平；像元趋势', False)

h('1  引言')
p('城市植被变化既有市域尺度的年度波动，也有局地斑块的增减。遥感可提供跨年对照，但不同观测指标反映的对象有别。例如，Ma等[1]用遥感影像和街景样本估计中国城市的季节绿视率，表征街道视角下可见的绿量；植被覆盖度则近似表征植被在地表的垂直投影比例。即使某一指标的市域均值上升，局地仍可能出现下降。')
p('长沙市东部较连续的植被斑块与中部较集中的低覆盖斑块，为比较市域变化与局地差异提供了场景。本文首先比较典型年份的覆盖等级及其空间分布，再用年度均值和距平对照NDVI与FVC的年际走势，最后依据像元斜率分区统计不同变化方向的空间范围。')

h('2  研究区、数据与方法')
h('2.1  研究区与资料', 2)
p('研究范围为湖南省东北部的长沙市行政区域（图1）。')
img(base.parent / '04_Figures' / '研究区位置.jpg', 8.5)
caption('图1  长沙市研究区区位')
p('遥感数据来自Terra MODIS植被指数产品（MOD13Q1），研究时段为2000—2022年。该产品的合成周期为16日，标称空间分辨率为250 m[2]。分析采用市域年度NDVI和FVC、年度FVC等级及NDVI像元趋势。')
h('2.2  指标估算与统计', 2)
p('归一化植被指数（NDVI）按式（1）计算。式中，ρ的下标NIR和red分别指近红外和红光波段[3]。').paragraph_format.keep_with_next = True
equation('NDVI',
         [subscript('ρ','NIR'), math_run('−'), subscript('ρ','red')],
         [subscript('ρ','NIR'), math_run('+'), subscript('ρ','red')], 1)
p('像元二分模型以裸土与植被的混合近似表示一个像元，按式（2）估算植被覆盖度[4]。').paragraph_format.keep_with_next = True
equation('FVC',
         [math_run('NDVI', True), math_run('−'), subscript('NDVI','s',True)],
         [subscript('NDVI','v',True), math_run('−'), subscript('NDVI','s',True)], 2)
p('NDVIₛ和NDVIᵥ分别为裸土与高覆盖植被端元的参考值，取NDVI分布的第0.5和第99.5百分位[5]。端元是否逐年更新及掩膜范围的跨期一致性仍需核查。')
p('对两张年度散点图，分别用坐标轴刻度建立图像坐标与指标值的线性映射，读取散点中心位置，并核对每个指标在2000—2022年均有23个年度读数。纵轴每移动一个图像像素，NDVI和FVC读数分别改变约0.00030和0.00037。这两个量仅描述图形的读取尺度，原始年均值的不确定性仍无法估计。对年份作最小二乘线性拟合，斜率表示每年平均变化量，决定系数R²表示线性拟合解释的变异比例。分别计算2000—2010年与2011—2022年的均值作描述性对照。年度距平是某年读数减去同一指标的23年均值，便于识别高于或低于自身平均水平的年份。')
p('像元空间趋势来自各像元年度NDVI对年份的线性斜率。分类界值为−0.010、−0.005、−0.001、0.001、0.005和0.010（每年）。靠近零的一级为基本不变，其余按正负方向与幅度各分为轻度、中度和明显三级。七类面积按表内合计归一化，并以面记录按分类编码汇总交叉核对。趋势分类依据为斜率阈值。现有资料未提供逐像元显著性检验。')

h('3  结果')
h('3.1  覆盖度的空间格局与等级构成', 2)
p('研究期内按年对FVC进行分级制图。图2选择2000年和2022年作为起止年对照，另选FVC低值年2011年、NDVI低值年2013年及NDVI最高年2020年，以观察不同年景下覆盖格局是否一致。五期图中，东部高覆盖斑块较连续，中部低覆盖斑块较集中。')
img(local_figures / '02-fvc-map-plate.jpg', 14.4)
caption('图2  长沙市2000、2011、2013、2020和2022年植被覆盖度分级')
caption('表1  植被覆盖度分级及面积构成')
table([['覆盖等级', 'FVC区间', '面积（km²）', '占比（%）'],
       ['低', '<30%', '263.49', '2.23'], ['中低', '[30%, 45%)', '444.17', '3.76'],
       ['中', '[45%, 60%)', '810.43', '6.87'], ['中高', '[60%, 75%)', '5128.40', '43.44'],
       ['高', '≥75%', '5158.08', '43.70']])
p('表1合计11804.57 km²，高和中高覆盖合计87.14%，低和中低覆盖合计5.99%。低覆盖类别在表中占比小，但从图2可见低值仍可能在局地集中。面积表未标注统计年份，因此只用于说明其统计范围内的等级构成。图2用于定性识别斑块位置和连续性，无法据图面颜色计算各区县覆盖面积。')

h('3.2  NDVI与FVC的年际变化并不同步', 2)
p('图3显示，NDVI首末年读数约由0.737升至0.757，线性斜率约为+0.0013/年（R²=0.37）。FVC首末年读数约由0.733降至0.717，斜率约为−0.0007/年（R²=0.05）。前后两段NDVI均值分别约为0.734和0.744，FVC分别约为0.719和0.703。FVC拟合解释约5%的年度变异，说明其波动远大于线性项所概括的变化。')
img(local_figures / '02-annual-trends.png', 16.0)
caption('图3  长沙市NDVI与FVC年度图读值、线性拟合及分段均值。着色区为2011—2022年。')
img(local_figures / '03-annual-anomaly-heatmap.png', 16.0)
caption('图4  年度距平（以0.001为单位）。正值高于该指标23年均值，负值低于该均值。')
p('距平最突出地呈现了两项指标的非同步波动。2004年FVC约低于自身均值0.043，而NDVI只低约0.002。2020年NDVI达到全期最高值，约高于自身均值0.029，同年FVC却约低于自身均值0.012（图4）。同一年份的NDVI和FVC相对各自均值可发生方向相反的变化，因此两项指标的高低年份应分别判读。图3给出指标的绝对水平，图4则以各自长期均值为基准突出偏离的方向和大小。2013年两项指标均为负距平，而2020年一正一负。两个例子分别说明了共同波动与方向分离，不能据少数年份推断两项指标在全时段的相关程度。以上差值和拟合仅作描述，前后两段的分界也不代表已经识别出的突变点。')

h('3.3  NDVI空间趋势以轻度改善为主', 2)
p('以趋势面积表合计11794.89 km²为分母，改善、基本不变和退化分别占68.83%、16.95%和14.22%（图5）。')
img(local_figures / '05-diverging-trends.png', 14.2)
caption('图5  NDVI像元斜率分级的面积构成。左侧为退化，右侧为改善，基本不变单列。')
img(earlier_figures / '05-trend-map.png', 14.2)
caption('图6  长沙市2000—2022年NDVI像元趋势的空间分布')
p('图6显示，退化斑块在中部较集中，改善区分布较广。轻度改善占全部面积66.87%，约占改善面积的97%。按分类编码汇总1684条面记录，不同面积字段归一化后的三类占比与趋势面积表相差不到0.02个百分点，但绝对面积口径存在差异。三个面积口径下，改善占比均约为68.82%—68.83%，退化均约为14.22%。这一核对支持三类趋势的面积排序。本文报告的绝对面积依据标有km²的统计表，其中改善与退化分别约为8118.74和1676.79 km²。')

h('4  讨论')
h('4.1  绿度、覆盖度与趋势面积的尺度差异', 2)
p('NDVI表示光谱绿度，FVC是通过端元换算得到的覆盖比例。市域年度FVC均值综合各像元的覆盖状态，像元NDVI斜率面积占比只统计落入各趋势阈值的范围，不能衡量各区变化幅度对市域均值的合计贡献。若FVC换算端元或有效像元范围随年变化，也可能影响跨年可比性。现有资料支持识别两类统计结果的差异，尚不足以分离光谱变化、模型参数和有效观测范围的相对贡献。')
p('轻度改善占改善面积约97%。大范围的微弱上升可能与局地较强下降并存。要判断整体变化幅度，需进一步获取各像元的斜率原值及有效面积。')
h('4.2  面向空间规划的分区判读', 2)
p('东部高覆盖区宜核查斑块间距和断点，筛选候选生态廊道。中部可叠置低覆盖区与NDVI负斜率区，并用高分辨率影像核验地表是否发生持续变化。长期低覆盖地段可结合绿地供给与用地条件评估增绿机会。')
p('树木和草地的生态效应有差异[6]，应结合地类资料和现场观察确认斑块组成。对存在分类歧义的重点地段，可借助高分辨率影像核验覆盖比例[7]，并用无人机和激光雷达资料进一步辨识植被结构[8]。市域尺度地图可用于筛查调查地段，尚不足以划定具体修复范围或估计干预收益。')
h('4.3  不确定性与后续检验', 2)
p('处理记录另载1 km，实际分析网格及重采样方式尚待核实。取得原始年度栅格和处理参数后，可在统一网格上比较固定端元与逐年端元所得的FVC序列，并以逐年面积表检验覆盖等级净变化与相互转换。进一步宜检验斜率分类对界值的敏感性，并考虑年际自相关后评估趋势显著性。')
p('若要检验中部退化是否与地表覆盖转换有关，应结合同期用地变化，并控制初始覆盖与气候波动等因素。')

h('5  结论')
p('长沙市代表年份的FVC图均显示东部覆盖较高、中部低值集聚。23年图读序列中NDVI整体上升，FVC波动较大，线性斜率微负且拟合度低。空间上，68.83%的统计面积归为NDVI改善区，其中绝大部分为轻度改善。市域均值、年度距平和像元趋势分区联合使用，可分别揭示总体方向、异常年份和局地差异。')
h('参考文献')
references = [
    'MA Y, CHEN P, GONG M, et al. The first seasonal green view index mapping dataset across Chinese cities powered by deep learning[J]. Scientific Data, 2025, 12: 1356. https://doi.org/10.1038/s41597-025-05706-1',
    'GOOGLE EARTH ENGINE. MOD13Q1.061 Terra Vegetation Indices 16-Day Global 250m[DB/OL]. [2026-12-28]. https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1',
    'TUCKER C J. Red and photographic infrared linear combinations for monitoring vegetation[J]. Remote Sensing of Environment, 1979, 8(2): 127-150. https://doi.org/10.1016/0034-4257(79)90013-0',
    'CARLSON T N, RIPLEY D A. On the relation between NDVI, fractional vegetation cover, and leaf area index[J]. Remote Sensing of Environment, 1997, 62(3): 241-252. https://doi.org/10.1016/S0034-4257(97)00104-1',
    '李培先, 郑江华, 刘萍. 2000—2014年乌鲁木齐市植被覆盖度时空变化分析[J]. 林业资源管理, 2016(4): 88-95. https://doi.org/10.13466/j.cnki.lyzygl.2016.04.017',
    'RAO P, TORREGGIANI D, TASSINARI P, et al. Do urban green spaces cool cities differently across latitudes? Spatial variability and climatic drivers of vegetation-induced cooling[J]. Sustainable Cities and Society, 2025, 130: 106513. https://doi.org/10.1016/j.scs.2025.106513',
    'SOTOMAYOR L N, LUCIEER A, TURNER D, et al. Mapping fractional vegetation cover in UAS RGB and multispectral imagery in semi-arid Australian ecosystems using CNN-based semantic segmentation[J]. Landscape Ecology, 2025, 40(8): 169. https://doi.org/10.1007/s10980-025-02193-y',
    'SOTOMAYOR L N, LUCIEER A, TURNER D, et al. From 2D labels to 3D structure: Scalable label transfer and benchmarking of 3D vegetation models in rangeland ecosystems[J]. ISPRS Open Journal of Photogrammetry and Remote Sensing, 2026: 100169. https://doi.org/10.1016/j.ophoto.2026.100169'
]
def add_reference_link(paragraph, url, label):
    tag = OxmlElement('w:hyperlink')
    tag.set(qn('r:id'), paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True))
    link_run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    for field, value in [('color', '000000'), ('sz', '18'), ('u', 'none')]:
        element = OxmlElement('w:' + field)
        element.set(qn('w:val'), value)
        props.append(element)
    link_run.append(props)
    value = OxmlElement('w:t')
    value.text = label
    link_run.append(value)
    tag.append(link_run)
    paragraph._p.append(tag)

for i, ref in enumerate(references, 1):
    name, url = ref.rsplit(' ', 1)
    paragraph = p(f'[{i}] {name} ', False)
    paragraph.paragraph_format.left_indent = Cm(.5)
    paragraph.paragraph_format.first_line_indent = Cm(-.5)
    paragraph.runs[0].font.size = Pt(9)
    label = 'DOI:'+url.split('doi.org/',1)[1] if 'doi.org/' in url else '产品目录'
    add_reference_link(paragraph, url, label)
h('AI使用说明', 2)
p('研究设计、遥感数据处理、原始图件制作及论文初稿均由作者独立完成。AI仅用于论文修订阶段，辅助核对年度读数与统计结果、重绘部分统计图、检索文献，以及调整部分文字与版式。', False)
doc.save(base / 'Changsha-formula-and-citations.docx')
