"""Revise the base Word manuscript in place, preserving figures, table, equations, and layout."""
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
# All 6 figures, captions, Table 1, and both editable OMML equations remain untouched.
updates = {
    1: (
        '摘要  单一市域均值易掩盖局地植被退化。基于2000—2022年长沙市MODIS归一化植被指数（NDVI）与植被覆盖度（FVC）资料，'
        '结合散点图近似读数、五期FVC分级图、覆盖面积表与像元NDVI斜率分区，对比分析市域年际变化和空间趋势。'
        '五期图均呈东部高覆盖连片、中部低覆盖集聚；未标年份面积表（11804.57 km²）中高与中高覆盖占87.14%。'
        '图读序列中NDVI微升（+0.0013/年，R²=0.37），FVC剧烈波动且弱降（−0.0007/年，R²=0.05）。'
        '像元趋势（11794.89 km²）以轻度改善为主（66.87%），但中度及明显退化（4.09%）超同级改善两倍且集中于中部。'
        '解读城市植被变化须联用多指标并严守数据边界。'
    ),
    2: '关键词  长沙市；植被覆盖度；归一化植被指数；年度距平；像元趋势',
    4: (
        '城市植被变化兼具市域年际波动与城内斑块分异，不同遥感指标刻画对象有别：'
        '结合遥感与街景估算的季节绿视率（GVI）反映街道可见绿量[1]，归一化植被指数（NDVI）表征地表光谱绿度，植被覆盖度（FVC）表征冠层垂直投影比例。'
        '中国112个城市观测表明，不透水面扩张的直接损失与局地间接绿度增强在老城区、新城区与郊区间显著分异[2]，仅看市域均值易掩盖局地退化。'
    ),
    5: (
        '长沙市东部连片高覆盖与中部低覆盖集聚并置，适宜检验市域总体与局地分异。'
        '本文围绕2000—2022年MODIS资料回答三项问题：（1）典型年景下FVC格局是否稳定及等级构成如何；'
        '（2）市域NDVI与FVC年际变化是否同步；（3）像元NDVI趋势的方向、幅度与空间分布特征如何。'
    ),
    8: '研究区为湖南省东北部的长沙市（辖6区3县市，图1），以2023年行政边界矢量在ArcGIS中裁剪。',
    11: (
        '遥感资料取自地理空间数据云2000—2022年MODIS 16日NDVI产品；MOD13Q1标称分辨率250 m[3]，'
        '但原记录载1 km且趋势面表585个单像元面恰为1 km²，实际产品型号、分析网格与重采样方式尚待原始栅格核实。'
        '本文依据年度NDVI与FVC散点图、FVC分级图、面积表及像元斜率图表分析。'
    ),
    13: 'NDVI由近红外（NIR）与红光（red）波段反射率ρ按式（1）定义[4]。',
    15: '像元二分模型将像元近似为裸土与纯植被线性混合，按式（2）估算FVC[5]。',
    17: (
        'NDVI同时响应水平覆盖与叶面积指数且在高覆盖区易饱和，与FVC并非等价量[5,6]。'
        '式（2）裸土端元NDVIₛ与植被端元NDVIᵥ取NDVI分布第0.5和99.5百分位[7]，但湿润高覆盖区裸土像元稀缺易致NDVIₛ偏差[8]；端元更新与掩膜一致性待核查。'
    ),
    18: (
        '市域年度NDVI和FVC取自两幅散点图近似读数：按刻度建像素线性映射读2000—2022年23点中心。'
        '纵轴1像素分别对应约0.00030（NDVI）和0.00037（FVC），仅反映读取尺度而非原始均值误差，亦非原始栅格重算。'
        '对年份作最小二乘拟合（斜率为年均变化，决定系数R²为线性解释比例），并算2000—2010年与2011—2022年均值及年度距平（读数减23年均值），分段仅作描述对照而非突变检验。'
    ),
    19: (
        '像元趋势取各像元年度NDVI对年份的线性斜率，按±0.010、±0.005、±0.001（每年）划为退化（明显、中度、轻度）、基本不变与改善（轻度、中度、明显）七级，'
        '按趋势表归一化并以1684条面记录汇总核对。分级仅反映方向与幅度，无逐像元显著性检验，严谨推断须控制时空自相关[9]。'
    ),
    22: (
        'FVC按水蚀区常用五级标准分级（表1）。图2选起止年2000和2022年、FVC低值年2011年、NDVI低值年2013年及峰值年2020年对照，五期均呈东部高覆盖连片、中部低覆盖集聚格局。'
    ),
    26: (
        '表1合计11804.57 km²，高与中高覆盖占87.14%（10286.48 km²），低与中低占5.99%，图2示低值集聚中部。'
        '表1未标统计年份，不能视作单年或多年平均；图2仅作定性判读，不可据图面颜色推算面积。'
    ),
    28: (
        '图3显示，NDVI由2000年约0.737升至2022年0.757（极值在2003年0.703、2020年0.768），斜率+0.0013/年（R²=0.37），两段均值0.734升至0.744；'
        'FVC由约0.733降至0.717（低谷在2004年0.668、2011年0.669），斜率−0.0007/年（R²=0.05），两段均值0.719降至0.703，波动远强于线性项。'
    ),
    33: (
        '年度距平揭示两指标脱钩（图4）：2011和2013年同为负距平，而2004年FVC偏低0.043时NDVI仅低0.002，2020年NDVI达峰值（+0.029）而FVC偏低（−0.012），异常年份须分别判读。'
    ),
    35: '按趋势表11794.89 km²统计，改善、基本不变和退化分占68.83%、16.95%和14.22%（图5）。',
    40: (
        '改善面积（8118.74 km²）为退化（1676.79 km²）的4.84倍，但幅度不对称：轻度改善占全市66.87%（7886.85 km²，占改善区97.14%），中度及明显改善仅1.97%（231.90 km²），而中度及明显退化达4.09%（481.90 km²），超同级改善两倍。'
        '图6示退化聚于中部外缘，中心核心夹杂改善斑块，外围广布轻度改善。汇总1684条面记录核验，三类占比与趋势表差小于0.02个百分点，面积采信km²表。'
    ),
    42: '4.1  指标尺度差异、可能机制与区域对照',
    43: (
        '市域FVC弱降与68.83%像元NDVI正斜率并存，因两者回答不同问题：FVC均值综合全区覆盖，NDVI斜率占比仅计阈值面积，大范围轻度上升与中部较强退化可相抵。'
        '机制上，高植被区NDVI易饱和[6]，湿润区裸土稀缺易致分位数端元扰动[8]，端元或掩膜变化亦可致脱钩，现有资料尚难拆分贡献。'
    ),
    44: (
        '区域对照上，中国112城研究示城市化损益呈圈层分异[2]，湖南2000—2022年Landsat研究示长株潭持续改善（63.9%）并承压[10]；跨区结果仅作对照而非验证，亦不可凭图归因于建设、人口、气候或管理。'
    ),
    45: '4.2  分区初筛判读与多源核验',
    46: (
        '市域图件仅适合作初筛，不足以划定修复边界或估算收益。东部高覆盖区宜排查斑块断点，中部可叠置低覆盖与负斜率区用高分辨率影像核验。'
        '欧洲多城市研究表明乔木白昼降温强于草地且受气候调控[11]，须结合地类确认组成；歧义区可借鉴无人机多光谱分割核验FVC[12]及激光雷达辨识三维结构[13]。'
    ),
    47: None,  # Merged cleanly into 46 for tighter flow without orphan gap
    48: '4.3  证据边界与后续检验',
    49: (
        '仍待检验四项边界：（1）核实MOD13Q1标称250 m与1 km记录及单像元面间的产品型号、重采样与合成[3]；'
        '（2）取得原始栅格与均值原表，对比固定与逐年端元影响[8]并补逐年转移矩阵弥补表1缺年；'
        '（3）检验阈值敏感性并控制时空自相关评估显著性[9]；（4）结合同期用地与气候数据检验中部退化成因。'
    ),
    50: None,
    52: (
        '（1）五期FVC图呈东部高覆盖连片、中部低覆盖集聚，未标年份表（11804.57 km²）高与中高覆盖占87.14%；'
        '（2）图读NDVI微升（+0.0013/年，R²=0.37），FVC剧烈波动且弱降（−0.0007/年，R²=0.05），2004与2020年脱钩；'
        '（3）趋势区（11794.89 km²）改善占68.83%（轻度66.87%），中度及明显退化（4.09%）超同级改善两倍并聚于中部，显著性与归因尚待原始数据检验。'
    ),
    63: (
        '研究设计、遥感数据处理、原始图件制作及论文初稿均由作者独立完成。'
        'AI仅用于论文修订阶段，辅助统计核对、部分统计图重绘、文献检索核验，以及文字与版式调整。'
    ),
}

# 13 verified GB/T 7714-2015 sequential references [1]-[13] (8 existing + 5 high-impact new).
references = [
    (
        'MA Y, CHEN P, GONG M, et al. The first seasonal green view index mapping dataset across Chinese cities powered by deep learning[J]. Scientific Data, 2025, 12(1): 1356.',
        'https://doi.org/10.1038/s41597-025-05706-1',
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
to_remove = []
for idx, text in updates.items():
    if text is None:
        to_remove.append(doc.paragraphs[idx]._p)
    else:
        set_paragraph_text(doc.paragraphs[idx], text)

ref_template = copy.deepcopy(doc.paragraphs[54]._p)
ai_heading_p = doc.paragraphs[62]._p
body = doc.element.body
old_ref_ps = [doc.paragraphs[i]._p for i in range(54, 62)]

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
assert not re.search(r'\d \d{3}', body_text), 'Found thousands-space separated number!'

doc.save(str(target_docx))
print(f'Saved revised DOCX to {target_docx}')
print(f'Verified {len(references)} sequential citations: {seen}')
