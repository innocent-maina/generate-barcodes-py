# Barcode Generator

This Python script generates **barcodes for items** listed in an Excel sheet.
Each barcode includes:

- **Top text** (customizable)
- **Barcode bars**
- **Bottom text** (customizable size & spacing)

It is designed for retail, warehouse, or ERP labeling workflows.

---

## Features

- Generate barcodes in **bulk** from Excel (`.xlsx`)
- Adjustable **top and bottom text font sizes**
- Adjustable **bottom text spacing** to reduce extra white space
- Saves barcodes as **PNG images** in a folder
- Compatible with **Git Bash, PowerShell, CMD**

---

## Requirements

```bash
pip install pandas openpyxl python-barcode pillow
