import pandas as pd
from barcode import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
import os

# -------------------------
# FILE CONFIG
# -------------------------
excel_file = "items.xlsx"
barcode_column = "BARCODE"
output_folder = "barcodes"

# -------------------------
# TEXT & LAYOUT CONFIG  👈 EDIT ONLY THIS SECTION
# -------------------------

# Fonts
top_font_size = 32
bottom_font_size = 4.5
dpi = 600
# Margins (pure white space)
margin_top = 15
margin_bottom = -30
side_margin_px = 12

# Text spacing
top_text_height = 15        # space reserved for top text
bottom_text_height = 3      # space reserved below barcode text

# Barcode geometry (scanner-safe)
module_height = 2.5
module_width = 0.2
quiet_zone = 0.5
text_distance = 2

# -------------------------
# SETUP
# -------------------------
os.makedirs(output_folder, exist_ok=True)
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
# GENERATE BARCODES
# -------------------------
for value in df[barcode_column].dropna():
    value = str(value).strip()

    barcode = Code128(value, writer=ImageWriter())
    filepath = barcode.save(
        os.path.join(output_folder, value),
        options=writer_options
    )

    # Open barcode image
    img = Image.open(filepath)
    bw, bh = img.size

    # Final canvas size
    new_width = bw + (side_margin_px * 2)
    new_height = (
        margin_top +
        top_text_height +
        bh +
        bottom_text_height +
        margin_bottom
    )

    new_img = Image.new("RGB", (new_width, new_height), "white")
    new_img.paste(
        img,
        (side_margin_px, margin_top + top_text_height)
    )

    draw = ImageDraw.Draw(new_img)

    # Load font
    try:
        font = ImageFont.truetype("arial.ttf", top_font_size)
    except:
        font = ImageFont.load_default()

    # Draw top text (centered)
    text_width = draw.textlength(value, font=font)
    draw.text(
        ((new_width - text_width) / 2, margin_top),
        value,
        fill="black",
        font=font
    )

    new_img.save(filepath)

print("✅ Barcodes generated with full margin & text control")
