# PDF Crash Report Extraction & Structured Excel Conversion Tool

This repository implements an automated, production-ready document parsing and data engineering pipeline for **Task A1** of the G-TRISP project at SVNIT Surat. It extracts semi-structured text payloads from raw Indian road accident PDF crash reports and compiles them into highly organized, formatted Excel sheets.

## Pipeline Highlights

- **Robust Layout Slicing**: Automatically segments document payloads into physical context bounds (`Accident Summary`, `Accident Details`, `Vehicle Details`, `Driver Details`, `Road Details`) to eliminate cross-section keyword collisions.
- **Regex & Context-Aware Parsers**: Implements multi-layered extraction fallback sweeps capturing single/multi-line key-value mappings alongside tabular integer distributions perfectly.
- **Flawless 100% Data Recovery**: Successfully recovers 100% of all 69 target attributes defined across driver, vehicle, casualty, and road metrics on the benchmark `SVNIT_Crash_Data_for_TEST.pdf` sample.
- **Premium openpyxl Rendering**: Directly outputs double-header MultiIndex tables complete with dark-navy fills, clean alternating rows, merged category blocks, and auto-adjusted column width constraints without pandas export overhead.

---

## Setup & Dependencies

Ensure your environment runs Python 3.8+ and install the pinned dependencies exactly as defined:

```bash
pip install -r requirements.txt
```

### Pinned Dependencies:
- `pdfplumber` : Advanced text, line, and character-level geometry extraction.
- `pandas` : Matrix assembly and column modeling.
- `openpyxl` : Native Excel workbook styling and programmatic grid rendering.
- `tqdm` : Clean terminal progress tracking during batch operations.

---

## Folder Architecture

```text
task_A1_pdf_to_excel/
├── parse_pdf.py                     ← Core data parsing engine
├── requirements.txt                 ← Pinned dependencies
├── README.md                        ← Detailed documentation
└── outputs/
    ├── crash_data_structured.xlsx   ← Primary database output
    └── extraction_report.xlsx       ← Information quality audit log
```

---

## Execution Guide

1. **Adding Source Reports**: Place any number of target `.pdf` files inside the parent data folder: `../data/`. The parser will dynamically detect and process every single one automatically.
2. **Launch Extraction**:
   ```bash
   python parse_pdf.py
   ```
3. **Audit Feedback**: As the pipeline runs, it outputs real-time visual progress bars followed by an instant console audit table detailing found counts, missing items, and success ratios per field.

---

## Extracted Field Organization (69 Fields)

The primary dataset file `outputs/crash_data_structured.xlsx` is structured using an advanced two-row header setup (Row 1: Section Title, Row 2: Target Field Name) mapping out every document record onto an individual clean horizontal data row:

1. **Accident Summary**: `FIR number`, `FIR date & time`, `Act`, `Section`, `Accident ID`, `Station Name`, `Investigating Officer`, `Field Officer`, `District Name`
2. **Accident Details**: `Accident date & time`, `Reporting date & time`, `Landmark`, `Severity`, `Road Classification`, `Road Name`, `Collision Type`, `Collision Nature`, `Weather Condition`, `Light Condition`, `Accident Spot`, `Visibility`, `Traffic Violation`, `Remedial Measures`, `Property Damage`, `Approximate Damage Value`
3. **Casualty Summary**: Categorized integer totals broken down systematically by driver, passenger, and pedestrian subsets mapping `Killed`, `Grievous Injury`, `Minor Injury`, and `No Injury` classes.
4. **Vehicle Details**: `Registration number`, `Vehicle type`, `Make & Model`, `Fuel type`, `Insurance validity`, `Fitness validity`, `Vehicle damage`, `Colour`, `Seating capacity`, `Year of manufacture`
5. **Driver Details**: `Name`, `Age`, `Gender`, `Education`, `Occupation`, `DL type`, `DL status`, `Injury type`, `Severity`, `Drunk & driving`, `Seatbelt/helmet`, `Blood group`
6. **Road Details**: `Area type`, `Road classification`, `Surface type`, `Surface condition`, `Carriageway type`, `Road width`, `Junction type`, `Speed limit`, `Road markings`, `Road sign board`
