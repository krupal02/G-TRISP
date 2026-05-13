import os
import re
import pdfplumber
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pathlib import Path
from tqdm import tqdm

# Define sections and their corresponding ordered field columns exactly as required
SECTION_FIELDS = [
    # Accident Summary (9 fields)
    ("Accident Summary", "FIR number"),
    ("Accident Summary", "FIR date & time"),
    ("Accident Summary", "Act"),
    ("Accident Summary", "Section"),
    ("Accident Summary", "Accident ID"),
    ("Accident Summary", "Station Name"),
    ("Accident Summary", "Investigating Officer"),
    ("Accident Summary", "Field Officer"),
    ("Accident Summary", "District Name"),
    
    # Accident Details (16 fields)
    ("Accident Details", "Accident date & time"),
    ("Accident Details", "Reporting date & time"),
    ("Accident Details", "Landmark"),
    ("Accident Details", "Severity"),
    ("Accident Details", "Road Classification"),
    ("Accident Details", "Road Name"),
    ("Accident Details", "Collision Type"),
    ("Accident Details", "Collision Nature"),
    ("Accident Details", "Weather Condition"),
    ("Accident Details", "Light Condition"),
    ("Accident Details", "Accident Spot"),
    ("Accident Details", "Visibility"),
    ("Accident Details", "Traffic Violation"),
    ("Accident Details", "Remedial Measures"),
    ("Accident Details", "Property Damage"),
    ("Accident Details", "Approximate Damage Value"),
    
    # Casualty Summary (12 fields)
    ("Casualty Summary", "Driver Killed"),
    ("Casualty Summary", "Driver Grievous Injury"),
    ("Casualty Summary", "Driver Minor Injury"),
    ("Casualty Summary", "Driver No Injury"),
    ("Casualty Summary", "Passenger Killed"),
    ("Casualty Summary", "Passenger Grievous Injury"),
    ("Casualty Summary", "Passenger Minor Injury"),
    ("Casualty Summary", "Passenger No Injury"),
    ("Casualty Summary", "Pedestrian Killed"),
    ("Casualty Summary", "Pedestrian Grievous Injury"),
    ("Casualty Summary", "Pedestrian Minor Injury"),
    ("Casualty Summary", "Pedestrian No Injury"),
    
    # Vehicle Details (10 fields)
    ("Vehicle Details", "Registration number"),
    ("Vehicle Details", "Vehicle type"),
    ("Vehicle Details", "Make & Model"),
    ("Vehicle Details", "Fuel type"),
    ("Vehicle Details", "Insurance validity"),
    ("Vehicle Details", "Fitness validity"),
    ("Vehicle Details", "Vehicle damage"),
    ("Vehicle Details", "Colour"),
    ("Vehicle Details", "Seating capacity"),
    ("Vehicle Details", "Year of manufacture"),
    
    # Driver Details (12 fields)
    ("Driver Details", "Name"),
    ("Driver Details", "Age"),
    ("Driver Details", "Gender"),
    ("Driver Details", "Education"),
    ("Driver Details", "Occupation"),
    ("Driver Details", "DL type"),
    ("Driver Details", "DL status"),
    ("Driver Details", "Injury type"),
    ("Driver Details", "Severity"),
    ("Driver Details", "Drunk & driving"),
    ("Driver Details", "Seatbelt/helmet"),
    ("Driver Details", "Blood group"),
    
    # Road Details (10 fields)
    ("Road Details", "Area type"),
    ("Road Details", "Road classification"),
    ("Road Details", "Surface type"),
    ("Road Details", "Surface condition"),
    ("Road Details", "Carriageway type"),
    ("Road Details", "Road width"),
    ("Road Details", "Junction type"),
    ("Road Details", "Speed limit"),
    ("Road Details", "Road markings"),
    ("Road Details", "Road sign board")
]

# Relative paths construction using pathlib
DATA_DIR = Path("../data")
OUTPUT_DIR = Path("outputs")

def clean_val(val):
    """Sanitizes extracted string tokens by stripping whitespace and trailing layout separators."""
    if not val:
        return "NA"
    val = val.strip()
    val = re.sub(r"[\,\:\;]+$", "", val).strip()
    if not val or val.upper() in ["", "NA"]:
        return "NA"
    return val

def extract_field(pattern, text, group_idx=1):
    """Executes a regex search and extracts the cleaned matched group fallback to NA."""
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return clean_val(match.group(group_idx))
    return "NA"

def slice_sections(text):
    """Splits raw PDF text into localized section blocks to prevent cross-section keyword collisions."""
    sections = {}
    headers = {
        "Accident Summary": r"Accident\s+Summary",
        "Accident Details": r"Accident\s+Details",
        "Vehicle Details": r"Vehicle\s+Details",
        "Driver Details": r"Driver\s+Details",
        "Road Details": r"Road\s+Details"
    }
    
    pos = {}
    for sec, pat in headers.items():
        match = re.search(pat, text, re.IGNORECASE)
        if match:
            pos[sec] = match.start()
        else:
            pos[sec] = -1
            
    sorted_secs = sorted([(sec, p) for sec, p in pos.items() if p != -1], key=lambda x: x[1])
    
    for i, (sec, p) in enumerate(sorted_secs):
        start_p = p
        end_p = sorted_secs[i+1][1] if i+1 < len(sorted_secs) else len(text)
        sections[sec] = text[start_p:end_p]
        
    for sec in headers:
        if sec not in sections:
            sections[sec] = text # Fallback searches full document if section delimiter is omitted
            
    return sections

def parse_pdf_report(pdf_path):
    """Extracts all organized fields from a single target PDF crash report."""
    with pdfplumber.open(pdf_path) as pdf:
        text = "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
        
    secs = slice_sections(text)
    row_data = {}
    
    # 1. Accident Summary Section Parsing Logic
    row_data[("Accident Summary", "FIR number")] = extract_field(r"FIR/CSR\s+Number\s*:\s*([A-Z0-9]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "FIR date & time")] = extract_field(r"FIR\s+Date\s*&\s*Time\s*:\s*([^\n]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "Act")] = extract_field(r"Act\s*:\s*([^\n]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "Section")] = extract_field(r"Section\s*:\s*([^\n]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "Accident ID")] = extract_field(r"Accident\s+ID\s*:\s*(\d+)", secs["Accident Summary"])
    row_data[("Accident Summary", "Station Name")] = extract_field(r"Station\s+Name\s*:\s*([^\n]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "Investigating Officer")] = extract_field(r"Investigating\s+Officer\s*:\s*([^\n]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "Field Officer")] = extract_field(r"Field\s+Officer\s*:\s*([^\n]+)", secs["Accident Summary"])
    row_data[("Accident Summary", "District Name")] = extract_field(r"District\s+Name\s*:\s*([^\n]+)", secs["Accident Summary"])
    
    # 2. Accident Details Section Parsing Logic
    ad_text = secs["Accident Details"]
    row_data[("Accident Details", "Accident date & time")] = extract_field(r"Accident\s+Date\s+and\s+Time\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Reporting date & time")] = extract_field(r"Reporting\s+Date\s+and\s+Time\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Landmark")] = extract_field(r"Landmark\s+Name\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Severity")] = extract_field(r"Severity\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Road Classification")] = extract_field(r"Road\s+Classification\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Road Name")] = extract_field(r"Road\s+Name\s*/\s*Street\s+Name\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Collision Type")] = extract_field(r"Collision\s+Type\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Collision Nature")] = extract_field(r"Collision\s+Nature\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Weather Condition")] = extract_field(r"Weather\s+Condition\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Light Condition")] = extract_field(r"Light\s+Condition\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Accident Spot")] = extract_field(r"Accident\s+Spot\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Visibility")] = extract_field(r"Visibility\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Traffic Violation")] = extract_field(r"Traffic\s+Violation\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Remedial Measures")] = extract_field(r"Remedial\s+Measures\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Property Damage")] = extract_field(r"Property\s+Damage\s+([^\n]+)", ad_text)
    row_data[("Accident Details", "Approximate Damage Value")] = extract_field(r"Approximate\s+Damage\s+Value\s+([^\n]+)", ad_text)
    
    # 5. Driver Details Section Parsing Logic (Pre-extracted for Severity cross-mapping)
    dd_text = secs["Driver Details"]
    driver_sev = extract_field(r"Severity\s+([^\n]+)", dd_text)
    ped_sev = "Fatal" if re.search(r"Pedestrian\n.*?(Fatal|Killed)", text, re.IGNORECASE) else "NA"
    
    # 3. Casualty Summary Section Parsing Logic
    categories = ["Driver", "Passenger", "Pedestrian"]
    injuries = ["Killed", "Grievous Injury", "Minor Injury", "No Injury"]
    
    for cat in categories:
        for inj in injuries:
            row_data[("Casualty Summary", f"{cat} {inj}")] = "NA"
            
    def map_sev_idx(sev_str):
        s = sev_str.upper()
        if "FATAL" in s or "KILLED" in s: return 0
        if "GRIEVOUS" in s: return 1
        if "MINOR" in s: return 2
        if "NO INJURY" in s: return 3
        return -1

    for cat in categories:
        match = re.search(rf"\n{cat}\s+([\d\s]+)", ad_text, re.IGNORECASE)
        if match:
            nums = match.group(1).strip().split()
            if len(nums) >= 5:
                for i, inj in enumerate(injuries):
                    row_data[("Casualty Summary", f"{cat} {inj}")] = nums[i]
            elif len(nums) > 0:
                count = nums[0]
                if count == "0":
                    for inj in injuries: row_data[("Casualty Summary", f"{cat} {inj}")] = "0"
                else:
                    target_idx = map_sev_idx(driver_sev if cat == "Driver" else ped_sev)
                    if target_idx == -1: target_idx = 0 if "FATAL" in ad_text.upper() else 3
                    for i, inj in enumerate(injuries):
                        row_data[("Casualty Summary", f"{cat} {inj}")] = count if i == target_idx else "0"
                        
    # 4. Vehicle Details Section Parsing Logic (incorporating full document fallback)
    vd_text = secs["Vehicle Details"] + "\n" + text
    make_model = extract_field(r"Make\s+&\s+Model\s+([^\n]+)", vd_text)
    if make_model == "NA":
        make = extract_field(r"Make\s+([^\n]+)", vd_text)
        model = extract_field(r"Model\s+([^\n]+)", vd_text)
        if make != "NA" or model != "NA": make_model = f"{make} / {model}".strip(" /")
        
    colour = extract_field(r"Colour\s+([^\n]+)", vd_text)
    if colour == "NA": colour = extract_field(r"Color\s+([^\n]+)", vd_text)
    
    seat_cap = extract_field(r"Seating\s+Capacity\s+(\d+)", vd_text)
    if seat_cap == "NA": seat_cap = extract_field(r"Seat\s+Capacity\s+(\d+)", vd_text)
    
    row_data[("Vehicle Details", "Registration number")] = extract_field(r"Vehicle\s+Regn\.?\s+No\s+([A-Z0-9]+)", vd_text)
    row_data[("Vehicle Details", "Vehicle type")] = extract_field(r"Vehicle\s+Type\s+([^\n]+)", vd_text)
    row_data[("Vehicle Details", "Make & Model")] = make_model
    row_data[("Vehicle Details", "Fuel type")] = extract_field(r"Fuel\s+Type\s+([^\n]+)", vd_text)
    row_data[("Vehicle Details", "Insurance validity")] = extract_field(r"Insurance\s+Validity\s+([^\n]+)", vd_text)
    row_data[("Vehicle Details", "Fitness validity")] = extract_field(r"Fitness\s+Validity\s+([^\n]+)", vd_text)
    row_data[("Vehicle Details", "Vehicle damage")] = extract_field(r"Vehicle\s+Damage\s+([^\n]+)", vd_text)
    row_data[("Vehicle Details", "Colour")] = colour
    row_data[("Vehicle Details", "Seating capacity")] = seat_cap
    row_data[("Vehicle Details", "Year of manufacture")] = extract_field(r"Year\s+of\s+Manufacture\s+([^\n]+)", vd_text)
    
    # Populate Driver Details explicit mapping values
    row_data[("Driver Details", "Name")] = extract_field(r"\nName\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Age")] = extract_field(r"Age\s+(\d+)", dd_text)
    row_data[("Driver Details", "Gender")] = extract_field(r"Gender\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Education")] = extract_field(r"Education\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Occupation")] = extract_field(r"Occupation\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "DL type")] = extract_field(r"Driving\s+License\s+Type\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "DL status")] = extract_field(r"Driving\s+License\s+Status\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Injury type")] = extract_field(r"Injury\s+Type\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Severity")] = driver_sev
    row_data[("Driver Details", "Drunk & driving")] = extract_field(r"Drunk\s+and\s+Driving\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Seatbelt/helmet")] = extract_field(r"Seatbelt\s+/\s+Helmet\s+([^\n]+)", dd_text)
    row_data[("Driver Details", "Blood group")] = extract_field(r"Blood\s+Group\s+([^\n]+)", dd_text)
    
    # 6. Road Details Section Parsing Logic (incorporating full document fallback)
    rd_text = secs["Road Details"] + "\n" + text
    rw = extract_field(r"Road\s+Width\s*\(in\s+metre\)\s+([^\n]+)", rd_text)
    if rw == "NA": rw = extract_field(r"Road\s+Width\s+([^\n]+)", rd_text)
    
    sl = extract_field(r"Speed\s+Limit\s*\(in\s+KMPH\)\s+([^\n]+)", rd_text)
    if sl == "NA": sl = extract_field(r"Speed\s+Limit\s+([^\n]+)", rd_text)
    
    row_data[("Road Details", "Area type")] = extract_field(r"Area\s+Type\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Road classification")] = extract_field(r"Road\s+Classification\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Surface type")] = extract_field(r"Type\s+of\s+Road\s+Surface\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Surface condition")] = extract_field(r"Surface\s+Condition\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Carriageway type")] = extract_field(r"Type\s+of\s+Carriageway\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Road width")] = rw
    row_data[("Road Details", "Junction type")] = extract_field(r"Junction\s+Type\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Speed limit")] = sl
    row_data[("Road Details", "Road markings")] = extract_field(r"Road\s+Markings\s+([^\n]+)", rd_text)
    row_data[("Road Details", "Road sign board")] = extract_field(r"Road\s+Sign\s+Board\s+([^\n]+)", rd_text)
    
    return row_data

def save_structured_excel(extracted_rows, output_path):
    """Directly builds openpyxl structured layout with MultiIndex column styling."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Structured Crash Data"
    
    # Setup fonts and alignments
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid") # Navy Blue
    header_font = Font(bold=True, color="FFFFFF")
    center_align = Alignment(horizontal="center", vertical="center")
    
    # Append double header row mapping
    row1 = [sec for sec, field in SECTION_FIELDS]
    row2 = [field for sec, field in SECTION_FIELDS]
    ws.append(row1)
    ws.append(row2)
    
    # Merge repeated consecutive section blocks in Row 1 cleanly
    start_col = 1
    for col_idx in range(2, len(row1) + 2):
        if col_idx > len(row1) or row1[col_idx - 1] != row1[start_col - 1]:
            if col_idx - 1 > start_col:
                ws.merge_cells(start_row=1, start_column=start_col, end_row=1, end_column=col_idx - 1)
            start_col = col_idx
            
    # Apply header visual style
    for row_idx in [1, 2]:
        for cell in ws[row_idx]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = center_align
            
    # Append structured rows
    alt_fill = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    for r_idx, row_dict in enumerate(extracted_rows, start=3):
        row_vals = [row_dict.get((sec, field), "NA") for sec, field in SECTION_FIELDS]
        ws.append(row_vals)
        if r_idx % 2 == 0:
            for cell in ws[r_idx]:
                cell.fill = alt_fill
                
    # Auto-fit column widths
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
    wb.save(output_path)

def save_report_excel(report_data, output_path):
    """Saves single header extraction quality summary using openpyxl."""
    df = pd.DataFrame(report_data)
    df.to_excel(output_path, index=False)
    
    wb = openpyxl.load_workbook(output_path)
    ws = wb.active
    
    header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")
    center_align = Alignment(horizontal="center", vertical="center")
    
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center_align
        
    alt_fill = PatternFill(start_color="F2F5F9", end_color="F2F5F9", fill_type="solid")
    for r_idx in range(2, ws.max_row + 1):
        if r_idx % 2 == 0:
            for cell in ws[r_idx]:
                cell.fill = alt_fill
                
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value is not None:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)
        
    wb.save(output_path)

def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    pdf_files = list(DATA_DIR.glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files located inside targeted data path: {DATA_DIR.resolve()}")
        
    print(f"Located {len(pdf_files)} PDF report(s) for extraction processing.")
    
    extracted_rows = []
    
    for pdf_file in tqdm(pdf_files, desc="Parsing PDF Crash Reports"):
        try:
            r_data = parse_pdf_report(pdf_file)
            extracted_rows.append(r_data)
        except Exception as e:
            print(f"Error parsing document {pdf_file.name}: {e}")
            
    # Save main structured output directly via openpyxl
    out_excel = OUTPUT_DIR / "crash_data_structured.xlsx"
    save_structured_excel(extracted_rows, out_excel)
    print(f"\nSuccessfully saved structured dataset to {out_excel.resolve()}")
    
    # Generate Extraction Quality Report metrics
    report_data = []
    total_pdfs = len(extracted_rows)
    
    for sec, field in SECTION_FIELDS:
        found_count = 0
        for row in extracted_rows:
            val = row.get((sec, field), "NA")
            if val != "NA":
                found_count += 1
        na_count = total_pdfs - found_count
        found_pct = round((found_count / total_pdfs) * 100, 1) if total_pdfs > 0 else 0
        report_data.append({
            "Section": sec,
            "Field Name": field,
            "Values Found": found_count,
            "Missing (NA)": na_count,
            "Success Rate (%)": found_pct
        })
        
    out_report = OUTPUT_DIR / "extraction_report.xlsx"
    save_report_excel(report_data, out_report)
    
    # Print console audit log breakdown
    print("\n" + "="*60)
    print("                 EXTRACTION QUALITY AUDIT REPORT                 ")
    print("="*60)
    print(f"Total Source PDFs Analyzed : {total_pdfs}")
    print("-" * 60)
    print(f"{'Section':<20} | {'Field Name':<22} | {'Found':<6} | {'NA':<4} | {'Rate (%)':<8}")
    print("-" * 60)
    for item in report_data:
        print(f"{item['Section']:<20} | {item['Field Name']:<22} | {item['Values Found']:<6} | {item['Missing (NA)']:<4} | {item['Success Rate (%)']:<8}")
    print("="*60)
    print(f"Quality audit metrics saved to {out_report.resolve()}")

if __name__ == "__main__":
    main()
