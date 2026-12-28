"""Assemble the selected map plate and the 23-year supplementary atlas."""
import csv
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from reportlab import rl_config
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas

edition = Path(__file__).resolve().parent
source = Path(sys.argv[1])
originals = {year: source / f'{year}.jpg' for year in range(2000, 2023)}
# Visually transcribed from the year printed in the upper-left of each source map.
printed_years = {**{year: year for year in originals},
                 2001: 2002, 2002: 2003, 2003: 2004, 2004: 2005, 2005: 2006, 2009: 2001}
with (edition / 'map-year-index.csv').open('w', encoding='utf-8-sig', newline='') as output:
    writer = csv.writer(output, lineterminator='\n')
    writer.writerow(['文件名', '图内年份', '年份核对'])
    for year in originals:
        writer.writerow([f'{year}.jpg', printed_years[year],
                         '一致' if year == printed_years[year] else '不一致，待核'])
for path in originals.values():
    with Image.open(path) as image:
        image.verify()

noto = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
label_font = ImageFont.truetype(noto, 40, index=2)
position = edition.parent / '04_Figures' / '研究区位置.jpg'
plate = Image.new('RGB', (2700, 2080), 'white')
draw = ImageDraw.Draw(plate)
panels = [
    ('(a) 长沙市区位', position),
    ('(b) 2000年 · 起始年', originals[2000]),
    ('(c) 2011年 · FVC低值', originals[2011]),
    ('(d) 2013年 · NDVI低值', originals[2013]),
    ('(e) 2020年 · NDVI最高', originals[2020]),
    ('(f) 2022年 · 末年', originals[2022]),
]
for i, (label, path) in enumerate(panels):
    x, y = (i % 2) * 1350, (i // 2) * 692
    draw.text((x + 20, y + 10), label, font=label_font, fill='#253C59')
    with Image.open(path) as image:
        map_image = ImageOps.contain(image.convert('RGB'), (1310, 609))
    plate.paste(map_image, (x + (1350 - map_image.width) // 2, y + 68))
(edition / 'figures').mkdir(exist_ok=True)
plate.save(edition / 'figures' / '01-fvc-map-atlas.jpg', quality=92, dpi=(360, 360))

pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
rl_config.useA85 = 0
atlas = canvas.Canvas(str(edition / 'Changsha-FVC-Atlas-2000-2022.pdf'), pagesize=A4)
atlas.setTitle('长沙市年度植被覆盖度分级图集（2000—2022年）')
atlas.setAuthor('')
width, height = A4
years = list(originals)
for start in range(0, len(years), 3):
    page_years = years[start:start + 3]
    atlas.setFillColor('#253C59')
    atlas.setFont('STSong-Light', 16)
    atlas.drawString(38, height - 40, '长沙市年度植被覆盖度分级图集')
    atlas.setFont('STSong-Light', 9)
    atlas.drawString(38, height - 57, '按文件名排序，保留图内年份及图例。外部编号与图内年份不一致时标为待核。')
    for i, year in enumerate(page_years):
        top = height - 79 - i * 239
        atlas.setFont('STSong-Light', 11)
        status = '（待核）' if year != printed_years[year] else ''
        atlas.drawString(48, top, f'{year}.jpg  |  图内年份：{printed_years[year]}年{status}')
        with Image.open(originals[year]) as original:
            raster = ImageOps.contain(original.convert('RGB'), (1780, 800))
        jpg = BytesIO()
        raster.save(jpg, 'JPEG', quality=91)
        map_width = width - 96
        map_height = map_width * raster.height / raster.width
        atlas.drawImage(ImageReader(jpg), 48, top - 8 - map_height, width=map_width, height=map_height)
    atlas.setFont('Helvetica', 9)
    atlas.drawCentredString(width / 2, 23, f'{start // 3 + 1} / 8')
    atlas.showPage()
atlas.save()
