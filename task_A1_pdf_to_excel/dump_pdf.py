import pdfplumber
from pathlib import Path

pdf_path = Path("../data/SVNIT Crash Data for TEST.pdf")
with pdfplumber.open(pdf_path) as pdf:
    text = "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])

with open("pdf_text.txt", "w", encoding="utf-8") as f:
    f.write(text)
print("Text dumped successfully.")
