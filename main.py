import pandas as pd
from barcode import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
import os

# -------------------------
# CONFIG
# -------------------------
excel_file = "items.xlsx"
barcode_column = "BARCODE"
output_folder = "barcodes"

# FONT SIZES
top_font_size = 20        # <-- EDIT THIS (top text)
bottom_font_size = 5     # <-- EDIT THIS (bottom text)

top_text_height = 20      # space reserved above barcode

os.makedirs(output_folder, exist_ok=True)

df = pd.read_excel(excel_file)

# Bottom text settings (python-barcode)
# writer_options = {
#     "write_text": True,
#     "font_size": bottom_font_size,
# }
writer_options = {
    "write_text": True,
    "font_size": bottom_font_size,
    "text_distance": 3,  # 👈 THIS is the big one
}


for value in df[barcode_column].dropna():
    value = str(value).strip()

    barcode = Code128(value, writer=ImageWriter())
    filepath = barcode.save(
        os.path.join(output_folder, value),
        options=writer_options
    )

    # Open generated barcode image
    img = Image.open(filepath)
    width, height = img.size

    # Create new image with space on top
    new_img = Image.new("RGB", (width, height + top_text_height), "white")
    new_img.paste(img, (0, top_text_height))

    # Draw top text
    draw = ImageDraw.Draw(new_img)

    try:
        # Use a real font if available (recommended)
        font = ImageFont.truetype("arial.ttf", top_font_size)
    except:
        font = ImageFont.load_default()

    text_width = draw.textlength(value, font=font)
    draw.text(
        ((width - text_width) / 2, 5),
        value,
        fill="black",
        font=font
    )

    new_img.save(filepath)

print("✅ Barcodes generated with adjustable top & bottom font sizes")
