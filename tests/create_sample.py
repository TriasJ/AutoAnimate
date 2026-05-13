"""Create a realistic sample presentation for testing AutoAnimate."""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

prs = Presentation()

# --- Slide 1: Title slide with shapes ---
slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # blank
title_box = slide1.shapes.add_textbox(Inches(1.5), Inches(0.5), Inches(10), Inches(1.5))
tf = title_box.text_frame
tf.text = "AutoAnimate Demo"
tf.paragraphs[0].font.size = Pt(44)
tf.paragraphs[0].font.bold = True
tf.paragraphs[0].font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)

subtitle = slide1.shapes.add_textbox(Inches(2), Inches(2.2), Inches(9), Inches(1))
subtitle.text_frame.text = "Automatic PowerPoint Animation via OpenXML"
subtitle.text_frame.paragraphs[0].font.size = Pt(22)
subtitle.text_frame.paragraphs[0].font.color.rgb = RGBColor(0x66, 0x66, 0x99)

# decorative shapes
slide1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.5), Inches(5), Inches(0.8), Inches(0.8))
slide1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(2), Inches(5.5), Inches(0.6), Inches(0.6))
slide1.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10), Inches(4.5), Inches(1), Inches(1))

# --- Slide 2: Numbered shapes ---
slide2 = prs.slides.add_slide(prs.slide_layouts[6])
header2 = slide2.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(8), Inches(0.8))
header2.text_frame.text = "Numbered Shape Animation"
header2.text_frame.paragraphs[0].font.size = Pt(28)
header2.text_frame.paragraphs[0].font.bold = True

colors = [
    RGBColor(0xE8, 0x4D, 0x4D),  # red
    RGBColor(0x4D, 0xA8, 0xE8),  # blue
    RGBColor(0x4D, 0xE8, 0x7A),  # green
    RGBColor(0xE8, 0xC4, 0x4D),  # yellow
    RGBColor(0xA8, 0x4D, 0xE8),  # purple
]
for i in range(5):
    shape = slide2.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(0.8 + i * 2.3), Inches(2.5),
        Inches(1.8), Inches(1.2),
    )
    shape.name = f"Step {i + 1}"
    shape.fill.solid()
    shape.fill.fore_color.rgb = colors[i]
    tf = shape.text_frame
    tf.text = f"Step {i + 1}"
    tf.paragraphs[0].font.size = Pt(18)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

# --- Slide 3: Ellipses for name-based filtering ---
slide3 = prs.slides.add_slide(prs.slide_layouts[6])
header3 = slide3.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(8), Inches(0.8))
header3.text_frame.text = "Name-Based Filtering"
header3.text_frame.paragraphs[0].font.size = Pt(28)
header3.text_frame.paragraphs[0].font.bold = True

# Mix of ellipses and rectangles
for i in range(3):
    ellipse = slide3.shapes.add_shape(
        MSO_SHAPE.OVAL,
        Inches(1 + i * 3.5), Inches(2),
        Inches(2), Inches(2),
    )
    ellipse.name = f"Ellipse {i + 1}"
    ellipse.fill.solid()
    ellipse.fill.fore_color.rgb = RGBColor(0x4D, 0xA8, 0xE8)

for i in range(2):
    rect = slide3.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(2 + i * 4), Inches(4.5),
        Inches(2.5), Inches(1.5),
    )
    rect.name = f"Box {i + 1}"
    rect.fill.solid()
    rect.fill.fore_color.rgb = RGBColor(0xE8, 0x4D, 0x4D)

# --- Slide 4: Directional layout ---
slide4 = prs.slides.add_slide(prs.slide_layouts[6])
header4 = slide4.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(8), Inches(0.8))
header4.text_frame.text = "Directional Animation"
header4.text_frame.paragraphs[0].font.size = Pt(28)
header4.text_frame.paragraphs[0].font.bold = True

positions = [
    (Inches(1), Inches(1.5)),
    (Inches(5), Inches(1.5)),
    (Inches(9), Inches(1.5)),
    (Inches(1), Inches(4)),
    (Inches(5), Inches(4)),
    (Inches(9), Inches(4)),
]
for i, (x, y) in enumerate(positions):
    shape = slide4.shapes.add_shape(MSO_SHAPE.STAR_5_POINT, x, y, Inches(2), Inches(2))
    shape.name = f"Star {i + 1}"
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0xE8, 0xC4, 0x4D)

output_path = "sample_presentation.pptx"
prs.save(output_path)
print(f"Created {output_path} with {len(prs.slides)} slides")
