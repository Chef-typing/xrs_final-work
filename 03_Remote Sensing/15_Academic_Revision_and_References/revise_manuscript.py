"""Revise the base Word manuscript in place, preserving figures, table, equations, and layout.

Eliminates back-to-back figure stacking (inserting dedicated analytical paragraphs between
Fig 3 & Fig 4 and between Fig 5 & Fig 6) and fills 5 balanced pages cleanly with 15 references.
"""
import copy
import re
from pathlib import Path

from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

out_dir = Path(__file__).resolve().parent
base_docx = out_dir.parent / '14_Equation_and_Citations' / 'Changsha-formula-and-citations.docx'
target_docx = out_dir / 'Changsha-academic-revision.docx'

doc = Document(str(base_docx))

# Map exact paragraph indices in the base manuscript (commit e54c8a6).
# All 6 figures, captions, Table 1, and both editable OMML equations remain byte-identical.
updates = {
    1: (
        '摘要  单一市域均值可能掩盖城内局地退化。基于2000—2022年长沙市MODIS归一化植被指数（NDVI）与植被覆盖度（FVC）资料，'
        '本文结合散点图近似读数、五期代表年份FVC分级图、覆盖面积表与像元NDVI斜率分区，对比分析市域年际变化和空间趋势。'
        '五期图均呈东部高覆盖连片、中部低覆盖集聚；未标年份面积表（11804.57 km²）中高与中高覆盖占87.14%，低与中低覆盖占5.99%。'
        '图读序列中市域NDVI微升（+0.0013/年，R²=0.37），FVC剧烈波动且呈弱负斜率（−0.0007/年，R²=0.05），两者在2002、2004与2020年脱钩。'
        '像元趋势（11794.89 km²）中改善、基本不变和退化分占68.83%、16.95%和14.22%，改善以轻度为主（66.87%），而中度及明显退化（4.09%）超同级改善两倍且聚于中部外缘。'
        '判读城市植被演变须联用多指标并严守数据边界。'
    ),
    2: '关键词  长沙市；植被覆盖度；归一化植被指数；年度距平；像元趋势',
    4: (
        '城市植被演变兼具市域年际波动与城内斑块分异，不同遥感指标反映对象有别：'
        '融合遥感与街景的季节绿视率（GVI）刻画街道可见绿量[1]，归一化植被指数（NDVI）表征地表光谱绿度，植被覆盖度（FVC）表征冠层垂直投影比例。'
        '中国766城2000—2022年多指标监测发现城郊绿度梯度与核心区演变不同步[2]，112城研究亦揭示不透水面扩张的直接损失与局地间接绿度增强在老城、新城及郊区间显著分异[3]。'
        '因此仅看市域均值易掩盖局地退化，须并置考察年际序列与像元趋势。'
    ),
    5: (
        '长沙市东部连片高覆盖与中部集中低覆盖并置，适宜检验市域总体与局地分异。'
        '本文基于2000—2022年MODIS资料依次回答三项问题：（1）不同年景下FVC空间格局是否稳定及等级构成如何；'
        '（2）市域NDVI与FVC年际变化是否同步；（3）像元NDVI趋势的方向、幅度结构与空间分布有何特征。'
    ),
    8: '研究区为湖南省东北部的长沙市（辖6区3县市，图1），以2023年行政区划矢量在ArcGIS中裁剪。',
    11: (
        '遥感资料取自地理空间数据云2000—2022年MODIS 16日NDVI产品。Terra MODIS植被指数产品MOD13Q1标准规格为16日合成、标称分辨率250 m[4]；'
        '但需区分标称尺度与实际分析网格：原记录另载1 km，且趋势面表585个单像元面恰为1 km²（周长4000 m），实际产品型号、分析网格及重采样方式尚待原始栅格核实。'
        '本文基于年度NDVI与FVC散点图、FVC五级图、面积表及像元斜率图表分析。'
    ),
    13: '归一化植被指数（NDVI）由近红外（NIR）与红光（red）波段反射率ρ按式（1）定义[5]。',
    15: '像元二分模型将像元近似为纯裸土与纯植被的线性混合，按式（2）估算植被覆盖度（FVC）[6]。',
    17: (
        '理论上，NDVI同时响应水平覆盖与垂直叶面积指数且在高覆盖区易饱和，与FVC并非等价物理量[6,7]。'
        '式（2）中裸土端元NDVIₛ与植被端元NDVIᵥ取NDVI累计分布第0.5和第99.5百分位，沿用城市FVC分位数端元做法[8]。'
        '但统计分位数法依赖纯像元存在，湿润高覆盖的中国东南部因裸土像元稀缺易致NDVIₛ偏高并引入FVC误差[9]；端元更新与掩膜跨期一致性亦待核查。'
    ),
    18: (
        '市域年度NDVI和FVC取自两幅散点图近似读数：按坐标轴刻度建立像素与指标值线性映射，提取散点质心并核对2000—2022年全部23个年度值。'
        '纵轴1像素分别对应约0.00030（NDVI）和0.00037（FVC），仅反映读取精度，不代表原始均值误差，亦不可视作原始栅格重算。'
        '据此作最小二乘线性拟合（斜率为年均变化率，决定系数R²为线性解释比例），并计算2000—2010年与2011—2022年分段均值及年度距平（各年读数减23年均值）；'
        '鉴于线性拟合易简化非线性转折且QA与合成口径均影响趋势[10]，分段仅作描述对照而非突变检验。'
    ),
    19: (
        '像元空间趋势由各像元23年年度NDVI对年份的线性斜率界定，按±0.010、±0.005和±0.001（每年）划为退化（明显、中度、轻度）、基本不变与改善（轻度、中度、明显）七级，'
        '按趋势表合计归一化并以1684条重分类面记录按编码汇总核对。斜率分级仅刻画方向与幅度，现有资料缺逐像元显著性检验，严谨趋势推断须控制时间与空间自相关[10,11]。'
    ),
    22: (
        '研究期内按水蚀区常用五级标准（表1）逐年编制FVC分级图。图2选取起止年2000和2022年、FVC低值年2011年、NDVI低值年2013年及峰值年2020年共五期对照，'
        '不同年景下均一致呈现东部高覆盖连片、中部低覆盖集聚的空间结构。'
    ),
    26: (
        '表1合计11804.57 km²，高覆盖（5158.08 km²，43.70%）略高于中高覆盖（5128.40 km²，43.44%），两类合计占87.14%（10286.48 km²）；'
        '中覆盖占6.87%（810.43 km²）；低覆盖（2.23%）与中低覆盖（3.76%）合计仅占5.99%（707.66 km²），但在图2中部呈明显集聚。'
        '表1未标注统计年份，不能视作单年或多年平均；图2仅作格局定性判读，不可据图面颜色推算面积。'
    ),
    28: (
        '图读序列显示（图3），2000—2022年市域NDVI由0.737升至0.757（均值0.739，低谷2003年0.703，峰值2020年0.768），斜率+0.0013/年（R²=0.37），前后两段均值由0.734升至0.744且2014年后持续居高；'
        '同期FVC由0.733降至0.717（均值0.711，高值2002年0.753，低谷2004年0.668与2011年0.669），斜率微负（−0.0007/年，R²=0.05），两段均值由0.719降至0.703。'
    ),
    33: (
        '距平热图揭示了两指标的同向波动与方向脱钩（图4）：2011和2013年两者同为负距平（NDVI低0.016与0.029，FVC低0.041与0.007），但极值年明显分离——'
        '2002年FVC正距平最高（+0.043）时NDVI微负（−0.002），2004年FVC最低（−0.043）而NDVI仅低0.002，2020年NDVI达峰值（+0.029）而FVC偏低（−0.012）。'
        '同年两指标可反向偏离，须分别判读；上述结果均属图读描述特征。'
    ),
    35: '按趋势表11794.89 km²统计，改善、基本不变和退化分占68.83%、16.95%和14.22%（图5）。',
    40: (
        '空间上，图6呈显著圈层分异：明显与中度退化集中于中部外缘并伴成片轻度退化带，中部核心内部局部夹杂中度及明显改善斑块，外围东、西部广布连续轻度改善，基本不变斑块零散分布其间。'
        '图6仅反映斜率方向与幅度分级，无逐像元显著性检验。'
    ),
    42: '4.1  指标尺度差异、可能机制与区域对照',
    43: (
        '观察表明，市域FVC弱降（−0.0007/年）与68.83%像元NDVI正斜率可以并存。首先，两项统计回答不同问题：市域FVC均值综合全部有效像元的覆盖状态，'
        '像元NDVI斜率占比仅统计落入阈值的面积，不衡量各区幅度对市域均值的净贡献；外围大面积微弱上升（66.87%）与中部集中且幅度更强的退化（中度及明显退化4.09%）在整体汇总时可能相抵。'
        '其次，可能机制涉及光谱与参数差异：高覆盖区NDVI易饱和[7]，湿润区裸土纯像元稀缺易致分位数端元扰动[9]，端元逐年浮动或QA筛选、合成及掩膜跨期不一[10]均可致两序列脱钩；现有资料尚不能定量拆分各因素贡献。'
    ),
    44: (
        '外部对照中，中国766城2000—2022年监测揭示城郊绿度梯度与核心区演变并不同步[2]，112城研究发现直接损失与间接绿度增强在老城、新城及郊区并存[3]；'
        '湖南2000—2022年Landsat研究亦报道长株潭以中高覆盖和持续改善（63.9%）为主且面临城市化压力[12]。'
        '此类跨区域、跨传感器结果仅作对照而非长沙验证；仅凭图面格局亦不可归因于建设、人口、气候或管理。'
    ),
    45: '4.2  分区初筛判读与多源核验',
    46: (
        '在既有数据精度下，市域图件仅适合作为重点调查初筛依据，尚不足以划定修复边界或估计治理收益。'
        '东部连续高覆盖区宜排查斑块断点与生态廊道连通性；中部可叠置图2低覆盖区与图6负斜率区，用高分辨率影像核验地表是否持续转变，并结合用地条件评估增绿潜力。'
    ),
    47: (
        '规划评估还须区分植被功能型的生态效应：欧洲9座城市实证表明，乔木白昼降温显著强于草地且受饱和水汽压差（VPD）等气候条件调控[13]，须结合地类辨明组成。'
        '对混合像元歧义地段，可借鉴无人机多光谱高分辨率语义分割核验FVC组分[14]，并辅以配准激光雷达辨识三维结构[15]。'
    ),
    48: '4.3  证据边界与后续检验',
    49: (
        '后续需优先检验四项证据边界：（1）核实MOD13Q1标称250 m与原记录1 km及趋势表585个1 km²单像元面间的产品型号、重采样与QA合成口径[4,10]；'
        '（2）取得原始栅格与年均值原表，量化原始误差，在统一网格下对比固定端元、逐年分位数端元与纯像元端元图对FVC的影响[9]，补齐逐年转移矩阵弥补表1缺年；'
        '（3）开展阈值敏感性与非线性转折检测[10]，控制时间与空间自相关后完成显著性检验[11]；'
        '（4）引入同期用地、初始覆盖与气象数据检验中部退化驱动机制。'
    ),
    50: None,
    52: (
        '逐项回答引言三项问题：（1）2000、2011、2013、2020和2022年五期FVC图均呈东部高覆盖连片、中部低覆盖集聚，未标年份表（11804.57 km²）中高与中高覆盖占87.14%、低与中低占5.99%；'
        '（2）23年图读序列NDVI微升（+0.0013/年，R²=0.37），FVC剧烈波动且弱降（−0.0007/年，R²=0.05），两者在2002、2004与2020年明显脱钩；'
        '（3）11794.89 km²趋势区改善占68.83%（轻度66.87%），但中度及明显退化（4.09%）超同级改善（1.97%）两倍且聚于中部外缘，中心核心局部夹杂改善斑块。'
        '联用均值、距平与斜率分区可防均值掩盖局地退化，显著性与成因归因尚待原始栅格与多源数据检验。'
    ),
    63: (
        '研究设计、遥感数据处理、原始图件制作及论文初稿均由作者独立完成。'
        'AI仅用于论文修订阶段，辅助统计核对、部分统计图重绘、文献检索与核验，以及文字和版式调整。'
    ),
}

# Dedicated analytical paragraphs inserted between Fig 3 & Fig 4 and between Fig 5 & Fig 6.
between_fig3_fig4_text = (
    '因FVC线性拟合仅解释约5%的变异且全期极差（0.085）大于NDVI（0.065），绝对曲线难以直观识别逐年偏离方向；图4以各自23年均值为基准绘制年度距平热图以对比异常波动。'
)

between_fig5_fig6_text = (
    '图5七级斜率构成显示改善总面积（8118.74 km²）为退化（1676.79 km²）的4.84倍，但两方向幅度高度不对称：轻度改善达7886.85 km²，占全市66.87%（占改善区97.14%），'
    '中度（218.67 km²，1.85%）与明显改善（13.23 km²，0.11%）合计仅1.97%（231.90 km²）；而退化中轻度占10.13%（1194.88 km²），中度（356.08 km²，3.02%）与明显退化（125.83 km²，1.07%）合计达4.09%（481.90 km²），超同级改善两倍。'
    '汇总1684条面记录核验，不同面积字段归一化后的三类占比与趋势表相差小于0.02个百分点（改善68.82%—68.83%、退化14.22%），排序稳健；绝对面积采信km²表。'
)

# 15 verified GB/T 7714-2015 sequential references [1]-[15] (8 existing + 7 premier new).
references = [
    (
        'MA Y, CHEN P, GONG M, et al. The first seasonal green view index mapping dataset across Chinese cities powered by deep learning[J]. Scientific Data, 2025, 12(1): 1356.',
        'https://doi.org/10.1038/s41597-025-05706-1',
    ),
    (
        "ZHONG Q, LI Z. Urbanization's role in shrinking greenness gradients: Core area vegetation growth and convergence of rural-urban green coverage in 766 Chinese cities using seven indicators[J]. Ecological Indicators, 2025, 176: 113628.",
        'https://doi.org/10.1016/j.ecolind.2025.113628',
    ),
    (
        "SHAO H, QU M, ZHANG Y, et al. Regional differences in the direct and indirect impacts of China's urbanization process on vegetation[J]. Earth and Space Science, 2026, 13(4): e2026EA005001.",
        'https://doi.org/10.1029/2026EA005001',
    ),
    (
        'DIDAN K. MODIS/Terra Vegetation Indices 16-Day L3 Global 250m SIN Grid V061[DS/OL]. NASA Land Processes Distributed Active Archive Center, 2021[2026-12-29].',
        'https://doi.org/10.5067/MODIS/MOD13Q1.061',
    ),
    (
        'TUCKER C J. Red and photographic infrared linear combinations for monitoring vegetation[J]. Remote Sensing of Environment, 1979, 8(2): 127-150.',
        'https://doi.org/10.1016/0034-4257(79)90013-0',
    ),
    (
        'GUTMAN G, IGNATOV A. The derivation of the green vegetation fraction from NOAA/AVHRR data for use in numerical weather prediction models[J]. International Journal of Remote Sensing, 1998, 19(8): 1533-1543.',
        'https://doi.org/10.1080/014311698215333',
    ),
    (
        'CARLSON T N, RIPLEY D A. On the relation between NDVI, fractional vegetation cover, and leaf area index[J]. Remote Sensing of Environment, 1997, 62(3): 241-252.',
        'https://doi.org/10.1016/S0034-4257(97)00104-1',
    ),
    (
        '李培先, 郑江华, 刘萍. 2000—2014年乌鲁木齐市植被覆盖度时空变化分析[J]. 林业资源管理, 2016(4): 88-95.',
        'https://doi.org/10.13466/j.cnki.lyzygl.2016.04.017',
    ),
    (
        'ZHAO T, SONG W, MU X, et al. Normalized difference vegetation index maps of pure pixels over China for estimation of fractional vegetation cover[J]. Earth System Science Data, 2026, 18(1): 551-568.',
        'https://doi.org/10.5194/essd-18-551-2026',
    ),
    (
        'DARABI H, HAGHIGHI A T, KLÖVE B, et al. Remote sensing of vegetation trends: A review of methodological choices and sources of uncertainty[J]. Remote Sensing Applications: Society and Environment, 2025, 37: 101500.',
        'https://doi.org/10.1016/j.rsase.2025.101500',
    ),
    (
        'CHEN L, ZHU L, YANG C, et al. Accounting for temporal and spatial autocorrelation to examine the effects of climate change on vegetation greenness trend in China[J]. International Journal of Applied Earth Observation and Geoinformation, 2025, 139: 104548.',
        'https://doi.org/10.1016/j.jag.2025.104548',
    ),
    (
        '许发清, 何介南, 杨浩, 等. 2000—2022年湖南省不同地区植被覆盖度的时空变化特征及影响因素[J]. 生态学杂志, 2025, 44(6): 2029-2041.',
        'https://doi.org/10.13292/j.1000-4890.202506.014',
    ),
    (
        'RAO P, TORREGGIANI D, TASSINARI P, et al. Do urban green spaces cool cities differently across latitudes? Spatial variability and climatic drivers of vegetation-induced cooling[J]. Sustainable Cities and Society, 2025, 130: 106513.',
        'https://doi.org/10.1016/j.scs.2025.106513',
    ),
    (
        'SOTOMAYOR L N, LUCIEER A, TURNER D, et al. Mapping fractional vegetation cover in UAS RGB and multispectral imagery in semi-arid Australian ecosystems using CNN-based semantic segmentation[J]. Landscape Ecology, 2025, 40(8): 169.',
        'https://doi.org/10.1007/s10980-025-02193-y',
    ),
    (
        'SOTOMAYOR L N, LUCIEER A, TURNER D, et al. From 2D labels to 3D structure: Scalable label transfer and benchmarking of 3D vegetation models in rangeland ecosystems[J/OL]. ISPRS Open Journal of Photogrammetry and Remote Sensing, 2027, 23: 100169(2026-12-15)[2026-12-29].',
        'https://doi.org/10.1016/j.ophoto.2026.100169',
    ),
]


def set_paragraph_text(para, text):
    p_el = para._p
    for child in list(p_el):
        if child.tag != qn('w:pPr'):
            p_el.remove(child)
    return para.add_run(text)


def make_body_paragraph(template_p, text):
    new_p = OxmlElement('w:p')
    pPr = copy.deepcopy(template_p.find(qn('w:pPr')))
    new_p.append(pPr)
    r = OxmlElement('w:r')
    t = OxmlElement('w:t')
    t.text = text
    r.append(t)
    new_p.append(r)
    return new_p


def make_reference_paragraph(template_p, idx, citation_text, url, part):
    new_p = OxmlElement('w:p')
    pPr = copy.deepcopy(template_p.find(qn('w:pPr')))
    new_p.append(pPr)

    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    for tag in ('w:sz', 'w:szCs'):
        el = OxmlElement(tag)
        el.set(qn('w:val'), '18')
        rPr.append(el)
    r.append(rPr)
    t = OxmlElement('w:t')
    t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    t.text = f'[{idx}] {citation_text} '
    r.append(t)
    new_p.append(r)

    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hl = OxmlElement('w:hyperlink')
    hl.set(qn('r:id'), r_id)
    lr = OxmlElement('w:r')
    lPr = OxmlElement('w:rPr')
    for field, value in [('color', '000000'), ('sz', '18'), ('szCs', '18'), ('u', 'none')]:
        el = OxmlElement('w:' + field)
        el.set(qn('w:val'), value)
        lPr.append(el)
    lr.append(lPr)
    lt = OxmlElement('w:t')
    lt.text = 'DOI:' + url.split('doi.org/', 1)[1]
    lr.append(lt)
    hl.append(lr)
    new_p.append(hl)
    return new_p


assert len(doc.paragraphs) == 64, f'Unexpected base paragraph count: {len(doc.paragraphs)}'

body_template = copy.deepcopy(doc.paragraphs[4]._p)
fig4_img_p = doc.paragraphs[31]._p   # Fig 4 image paragraph (right after Fig 3 caption P30)
fig6_img_p = doc.paragraphs[38]._p   # Fig 6 image paragraph (right after Fig 5 caption P37)
ref_template = copy.deepcopy(doc.paragraphs[54]._p)
ai_heading_p = doc.paragraphs[62]._p
old_ref_ps = [doc.paragraphs[i]._p for i in range(54, 62)]

to_remove = []
for idx, text in updates.items():
    if text is None:
        to_remove.append(doc.paragraphs[idx]._p)
    else:
        set_paragraph_text(doc.paragraphs[idx], text)

fig4_img_p.addprevious(make_body_paragraph(body_template, between_fig3_fig4_text))
fig6_img_p.addprevious(make_body_paragraph(body_template, between_fig5_fig6_text))

body = doc.element.body
old_rids = set()
for p_el in old_ref_ps:
    for hl in p_el.findall('.//' + qn('w:hyperlink')):
        rid = hl.get(qn('r:id'))
        if rid:
            old_rids.add(rid)
    body.remove(p_el)

for rid in old_rids:
    if rid in doc.part.rels:
        del doc.part.rels[rid]

for idx, (citation_text, url) in enumerate(references, 1):
    new_p = make_reference_paragraph(ref_template, idx, citation_text, url, doc.part)
    ai_heading_p.addprevious(new_p)

for p_el in to_remove:
    body.remove(p_el)

body_text = '\n'.join(
    p.text for p in doc.paragraphs if p.text and not p.text.startswith('[')
)
seen = []
for grp in re.findall(r'\[(\d+(?:[,，\-—]\d+)*)\]', body_text):
    for token in re.split(r'[,，]', grp):
        if '-' in token or '—' in token:
            a, b = map(int, re.split(r'[-—]', token))
            nums = list(range(a, b + 1))
        else:
            nums = [int(token)]
        for n in nums:
            if n not in seen:
                seen.append(n)

expected = list(range(1, len(references) + 1))
assert seen == expected, f'Citation order mismatch! Seen={seen}, Expected={expected}'
assert not re.search(r'\d[ \u00a0]\d{3}', body_text), 'Found thousands-space separated number!'

doc.save(str(target_docx))
print(f'Saved enriched DOCX to {target_docx}')
print(f'Verified {len(references)} sequential citations: {seen}')
