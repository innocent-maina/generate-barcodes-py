import pandas as pd
from barcode import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont, ImageChops
from reportlab.lib.pagesizes import mm
from reportlab.pdfgen import canvas
import os

# -------------------------
# FILE CONFIG
# -------------------------
excel_file = "items.xlsx"
barcode_column = "BARCODE"
output_folder = "barcodes"

os.makedirs(output_folder, exist_ok=True)

# -------------------------
# TEXT & LAYOUT CONFIG
# -------------------------

# Fonts
font_path = "Roboto-Regular.ttf"  # <-- change to your .ttf font
top_font_size = 20
bottom_font_size = 5

# Margins (pixels)
margin_top = 6
margin_bottom = 6
side_margin_px = 12

# Text spacing
top_text_height = 12        # space reserved for top text (already present)
bottom_text_height = 6      # space reserved below barcode text

# Barcode geometry (scanner-safe)
module_height = 3
module_width = 0.25
quiet_zone = 0.5
text_distance = 1.5

# DPI (high quality for small labels)
dpi = 600

# -------------------------
# PDF CONFIG (physical size)
# -------------------------
label_width_cm = 2.5
label_height_cm = 1.0

# -------------------------
# LOAD EXCEL
# -------------------------
df = pd.read_excel(excel_file)

writer_options = {
    "module_height": module_height,
    "module_width": module_width,
    "write_text": True,
    "font_size": bottom_font_size,
    "text_distance": text_distance,
    "quiet_zone": quiet_zone,
    "dpi": dpi
}

# -------------------------
# HELPER: LOAD FONT
# -------------------------
def load_font(size):
    try:
        return ImageFont.truetype(font_path, size)
    except Exception as e:
        print(f"⚠ Font load failed: {e}, using default font")
        return ImageFont.load_default()

top_font = load_font(top_font_size)

# -------------------------
# HELPER: CROP WHITE BOTTOM (optional)
# -------------------------
def crop_bottom_whitespace(img):
    bg = Image.new(img.mode, img.size, "white")
    diff = ImageChops.difference(img, bg)
    bbox = diff.getbbox()
    if bbox:
        return img.crop(bbox)
    return img

# -------------------------
# GENERATE BARCODES
# -------------------------
for value in df[barcode_column].dropna():
    value = str(value).strip()

    # Generate barcode PNG
    barcode = Code128(value, writer=ImageWriter())
    filepath = os.path.join(output_folder, f"{value}.png")
    barcode.save(filepath, options=writer_options)

    # Open barcode image and crop extra whitespace
    img = Image.open(filepath)
    img = crop_bottom_whitespace(img)
    bw, bh = img.size

    # Final canvas with margins
    new_width = bw + (side_margin_px * 2)
    new_height = margin_top + top_text_height + bh + bottom_text_height + margin_bottom

    new_img = Image.new("RGB", (new_width, new_height), "white")
    new_img.paste(img, (side_margin_px, margin_top + top_text_height))

    # Save final PNG
    new_img.save(filepath, format="PNG", optimize=True)

    # -------------------------
    # CREATE PDF (1 barcode per PDF, exact size)
    # -------------------------
    pdf_path = os.path.join(output_folder, f"{value}.pdf")
    label_width_mm = label_width_cm * 10
    label_height_mm = label_height_cm * 10

    c = canvas.Canvas(pdf_path, pagesize=(label_width_mm * mm, label_height_mm * mm))

    # Convert image size from pixels to points (1 inch = 72 points)
    img_width_pt = new_img.width * 72 / dpi
    img_height_pt = new_img.height * 72 / dpi

    # Center the image on the PDF page
    x = (label_width_mm * mm - img_width_pt) / 2
    y = (label_height_mm * mm - img_height_pt) / 2

    c.drawImage(
        filepath,
        x,
        y,
        width=img_width_pt,
        height=img_height_pt,
        preserveAspectRatio=True,
        mask='auto'
    )

    c.showPage()
    c.save()

print("✅ Barcodes generated as PNG and PDF (2.5x1 cm pages) with single top text")
