from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

base = Path(__file__).resolve().parent
doc = Document()
doc.core_properties.author = ''
doc.core_properties.title = '2000—2022年长沙市植被覆盖度时空格局及变化趋势'
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.top_margin = Cm(1.75)
section.bottom_margin = Cm(1.55)
section.left_margin = section.right_margin = Cm(2.1)
for name, size in [('Normal', 11), ('Title', 20), ('Heading 1', 13), ('Heading 2', 11), ('Caption', 9)]:
    style = doc.styles[name]
    style.font.name = 'Noto Serif CJK SC' if name == 'Normal' else 'Noto Sans CJK SC'
    style.font.size = Pt(size)
    style.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'), style.font.name)
    style.font.color.rgb = RGBColor.from_string('253C59' if name != 'Normal' else '202929')
    style.paragraph_format.space_before = Pt(7 if name.startswith('Heading') else 0)
    style.paragraph_format.space_after = Pt(5)
    style.paragraph_format.line_spacing = 1.0
header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
run = header.add_run('长沙市植被覆盖度时空格局及变化趋势')
run.font.size = Pt(8)
run.font.color.rgb = RGBColor.from_string('55708D')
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
    return cap

def img(file, width):
    doc.add_picture(str(base / 'figures' / (file + '.png')), width=Cm(width))
    para = doc.paragraphs[-1]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_after = Pt(2)
    para.paragraph_format.keep_with_next = True

def table(rows, row_shades=None):
    t = doc.add_table(rows=0, cols=len(rows[0]))
    t.style = 'Table Grid'
    for i, row in enumerate(rows):
        for cell, value in zip(t.add_row().cells, row):
            cell.text = str(value)
            if i == 0 or row_shades:
                shading = OxmlElement('w:shd')
                shading.set(qn('w:fill'), 'DDEFFA' if i == 0 else row_shades[i - 1])
                cell._tc.get_or_add_tcPr().append(shading)
            for para in cell.paragraphs:
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                para.paragraph_format.space_before = Pt(2)
                para.paragraph_format.space_after = Pt(2)
                for run in para.runs:
                    run.font.size = Pt(9.5)
                    run.bold = i == 0

title = doc.add_heading('2000—2022年长沙市植被覆盖度\n时空格局及变化趋势', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p('摘要  基于2000—2022年长沙市MODIS归一化植被指数（NDVI）、植被覆盖度（FVC）分级图及像元趋势分类资料，分析植被的空间格局、年际变化与趋势分区。代表年份均呈现东部覆盖较高、中部低值较集中的格局。年度图读结果显示，市域NDVI线性拟合斜率约为+0.0013/年，FVC约为−0.0007/年，其线性拟合优度仅为0.05。按NDVI像元斜率分级，改善、基本不变和退化区分别占68.83%、16.95%和14.22%，改善面积以轻度改善为主。区域均值和像元趋势面积反映不同层面的变化，需结合空间位置与统计口径解读。', False)
p('关键词  长沙市；植被覆盖度；NDVI；遥感时间序列；像元趋势', False)
h('1  引言')
p('连续遥感观测有助于识别城市植被的长期变化，但一些空间差异会在市域均值中被掩盖。Ma等[1]结合多源遥感影像和街景样本，建立中国城市季节绿视率数据集，展示了城市绿量的另一种观测尺度。绿视率表征街道可见绿量，FVC近似表征地表植被的垂直投影比例。对长沙市而言，城镇集中分布的中部和植被较连续的东部同时纳入市域统计，有必要并列考察均值变化与空间分异。')
p('本文采用2000—2022年连续23年的资料，沿三个层面分析长沙市植被变化：覆盖度的空间格局、NDVI与FVC的年际走势，以及不同像元趋势区的面积与位置。')
h('2  研究区、数据与方法')
p('长沙市位于湖南省东北部，研究范围为长沙市行政区域（图1a）。空间资料包括23幅年度FVC分级图、NDVI像元趋势图和对应的分区面积资料。时间资料为按年绘制的NDVI、FVC市域均值散点图。数据记录标称产品为Terra MOD13Q1，其V6.1目录规格为16日合成、250 m[2]。处理记录另载1000 m，实际分析网格、产品版本及是否重采样仍待核实。')
p('NDVI为近红外与红光反射率之差除以两者之和。覆盖度以像元二分模型估算，即 FVC = (NDVI − NDVIₛ) / (NDVIᵥ − NDVIₛ)。资料记载的NDVIₛ和NDVIᵥ分别取累计频率0.5%和99.5%处的指数值，该端元取值思路有城市应用先例[3]。端元是否逐年更新、年内掩膜与合成细节缺少完整记录。FVC按表1所示阈值划为五级。')
p('像元趋势按年度NDVI对年份进行最小二乘线性拟合，并以−0.010、−0.005、−0.001、0.001、0.005、0.010为分级界值。−0.001至0.001附近划为基本不变，两侧依斜率符号和幅度分为各三级。面积比例以表内各类面积合计为分母，并按分类编码汇总Excel面记录交叉核查。市域年度值从散点图标记中心和坐标刻度读取，分别拟合时间斜率，并比较2000—2010年与2011—2022年的均值。分段用于描述前后差异。')
doc.add_page_break()

h('3  结果')
h('3.1  植被覆盖空间格局与等级构成', 2)
img('01-fvc-map-atlas', 16.6)
caption('图1  长沙市研究区及2000、2011、2022年植被覆盖度分级')
p('2000、2011与2022年分别表征序列的起点、中间年份和终点。三期地图在市域尺度上呈现相近的基本格局，东部高覆盖斑块较连片，中部低覆盖斑块较集中。图幅仅支持分布特征的定性比较，局部颜色差异不能直接换算为面积，也不足以识别某一等级的连续扩张。')
caption('表1  植被覆盖度分级及面积构成')
table([['覆盖等级', 'FVC区间', '面积（km²）', '占比（%）'],
       ['低', '<30%', '263.49', '2.23'], ['中低', '[30%, 45%)', '444.17', '3.76'],
       ['中', '[45%, 60%)', '810.43', '6.87'], ['中高', '[60%, 75%)', '5128.40', '43.44'],
       ['高', '≥75%', '5158.08', '43.70']],
      row_shades=['FDF1ED', 'FDF7E7', 'EFF9F2', 'E9F5FD', 'E6EFFA'])
p('等级面积表合计11 804.57 km²。高覆盖和中高覆盖面积相近，分别占43.70%和43.44%，两级合计87.14%。高覆盖仅比中高覆盖多29.67 km²。低与中低覆盖合计5.99%，但其局部集聚仍值得关注。面积资料未标注对应年份，表1用于描述该统计口径下的结构，无法与某个年度地图逐类定量对照。')
doc.add_page_break()

h('3.2  NDVI与FVC的年际差异', 2)
p('NDVI图读值在约0.703—0.768之间，2003年最低、2020年最高。2000年至2022年首尾读数约由0.737升至0.757，线性斜率约为+0.0013/年，拟合优度为0.37。后段均值约0.744，高于前段的0.734。序列仍有明显年际波动，尤其是2013年的阶段性低值。')
img('02-annual-trends', 16.3)
caption('图2  长沙市NDVI与FVC年度变化。虚线为线性拟合，着色区为2011—2022年。')
p('相比之下，FVC首尾约由0.733降至0.717，后段均值较前段低约1.54个百分点。2002年和2004年分别出现全序列最高与最低读数，随后仍出现多次波动。线性拟合解释约5%的年度变异，弱负斜率主要用于概括总体方向，不能用来推断各年持续下降。')
img('03-annual-anomaly-heatmap', 16.4)
caption('图3  NDVI与FVC年度距平。各格为年度图读值减去该指标23年均值，以0.001为单位。')
p('距平图显示，NDVI低值集中在2003年和2013年，FVC低值则出现在2004年和2011年。2020年NDVI高于自身均值而FVC低于自身均值，说明两项指标的年度波动并不同步。读数精度受原图限制，分段、拟合和距平仅用于描述。')
doc.add_page_break()

h('3.3  植被变化趋势的面积与空间分异', 2)
p('按七级统计表内合计11 794.89 km²归并，改善区约8 118.74 km²，占68.83%，为退化区的约4.84倍。基本不变区约1 999.36 km²，占16.95%，退化区约1 676.79 km²，占14.22%。轻度改善占总面积66.87%，约相当于全部改善区的97%，说明正向变化主要集中在较低斜率等级。')
img('04-diverging-trends', 15.9)
caption('图4  长沙市NDVI像元趋势面积。向左表示退化，向右表示改善，基本不变单列。')
img('05-trend-map', 15.2)
caption('图5  长沙市NDVI像元趋势空间分布。地图沿用分类图例。')
p('退化斑块较集中地出现在中部，改善区分布较广（图5）。将1 684个面记录按类别汇总后，两种面积字段计算的比例与分级面积表一致到约0.02个百分点，绝对面积口径存在差异。本文采用带km²单位的分级面积表作为绝对面积依据。')
doc.add_page_break()

h('4  讨论与结论')
h('4.1  市域指标与空间趋势的关系', 2)
p('NDVI斜率分区统计关注符合特定阈值的面积，FVC年度序列关注市域覆盖度均值。前者弱改善面积较大，后者拟合微降，两者可以并存。斜率面积占比不体现每个像元变化的完整幅度。FVC又取决于NDVI到覆盖比例的换算，若不同年份所用端元或有效像元范围有变，市域均值的可比性还会受到影响。现有资料不足以检验这些因素对两组结果的贡献。')
h('4.2  规划含义与结论', 2)
p('长沙市三期地图的东西差异与像元趋势分布提示，东部连片高覆盖区域值得纳入生态连通性评估，中部应优先核查低覆盖与负斜率斑块的叠置关系。已有跨城市研究分别对树木和草地的降温作用进行比较[4]，提示覆盖比例与实际生态效应应分别核验。高分辨率影像和无人机资料可为局地植被结构的识别提供补充[5]。对长沙市的具体规划判断，还需叠加土地利用、建设及气候资料并开展现场复核。')
p('总体上，长沙市植被覆盖呈东部较高、中部低值较集中的格局。市域年度NDVI图读值总体上行，FVC波动较大且仅有弱负拟合。像元斜率改善区占68.83%，主要为轻度改善。统计期未注明的等级面积、缺失的原始年度数表与逐年度分级面积，限制了对等级转移和驱动机制的判断。')
h('参考文献')
references = [
    'MA Y, CHEN P, GONG M, et al. The first seasonal green view index mapping dataset across Chinese cities powered by deep learning[J]. Scientific Data, 2025, 12: 1356. https://doi.org/10.1038/s41597-025-05706-1',
    'GOOGLE EARTH ENGINE. MOD13Q1.061 Terra Vegetation Indices 16-Day Global 250m[DB/OL]. [2026-12-28]. https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD13Q1',
    '李培先, 郑江华, 刘萍. 2000—2014年乌鲁木齐市植被覆盖度时空变化分析[J]. 林业资源管理, 2016(4): 88-95. https://doi.org/10.13466/j.cnki.lyzygl.2016.04.017',
    'RAO P, TORREGGIANI D, TASSINARI P, et al. Do urban green spaces cool cities differently across latitudes? Spatial variability and climatic drivers of vegetation-induced cooling[J]. Sustainable Cities and Society, 2025, 130: 106513. https://doi.org/10.1016/j.scs.2025.106513',
    'SOTOMAYOR L N, LUCIEER A, TURNER D, et al. From 2D labels to 3D structure: Scalable label transfer and benchmarking of 3D vegetation models in rangeland ecosystems[J]. ISPRS Open Journal of Photogrammetry and Remote Sensing, 2026: 100169. https://doi.org/10.1016/j.ophoto.2026.100169'
]
for i, ref in enumerate(references, 1):
    paragraph = p(f'[{i}] {ref}', False)
    paragraph.paragraph_format.left_indent = Cm(.5)
    paragraph.paragraph_format.first_line_indent = Cm(-.5)
    paragraph.paragraph_format.space_after = Pt(3)
    paragraph.runs[0].font.size = Pt(9)
h('AI使用说明', 2)
p('作者确定研究问题与范围并提供研究资料。AI协助资料校验、年度图读、统计复算、图件重排、文献检索、文字起草与编辑。', False)
doc.save(base / 'Changsha-bright-edition.docx')
