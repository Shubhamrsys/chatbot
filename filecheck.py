import pandas as pd
import os
from pathlib import Path

# ============================================================
# CONFIGURE YOUR PATH HERE
# ============================================================
dataset_path = r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS\mimic-iv-clinical-database-demo-2.2\dataset"  # <-- CHANGE THIS to your 'dataset' folder path

# Example paths (adjust based on your actual folder structure):
# dataset_path = r"C:/Users/Shubham.Athare/Desktop/dataset"
# OR
# dataset_path = r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS\dataset"

# ============================================================
# AUTOMATICALLY FIND HOSP AND ICU FOLDERS
# ============================================================

# Look for hosp and icu folders
hosp_path = None
icu_path = None

for item in os.listdir(dataset_path):
    item_path = os.path.join(dataset_path, item)
    if os.path.isdir(item_path):
        if item.lower() == 'hosp':
            hosp_path = item_path
        elif item.lower() == 'icu':
            icu_path = item_path

if hosp_path is None:
    # Try to find any folder that might contain MIMIC files
    for item in os.listdir(dataset_path):
        item_path = os.path.join(dataset_path, item)
        if os.path.isdir(item_path):
            files = os.listdir(item_path)
            if 'admissions.csv' in files or 'patients.csv' in files:
                hosp_path = item_path
                print(f"Found hosp data in: {item_path}")
                break

print(f"\n📁 Dataset path: {dataset_path}")
print(f"📁 Hosp folder: {hosp_path}")
print(f"📁 ICU folder: {icu_path}")

# ============================================================
# FUNCTION TO EXPLORE A CSV FILE
# ============================================================

def explore_csv(file_path, file_name):
    """Extract column names, data types, and sample rows from a CSV file"""
    
    if not os.path.exists(file_path):
        return None
    
    try:
        # Read first 3 rows and get column info
        df_sample = pd.read_csv(file_path, nrows=3)
        
        # Get file size
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # MB
        
        # Get total rows (optional - can be slow for large files)
        # For large files, skip counting total rows
        try:
            total_rows = sum(1 for _ in open(file_path)) - 1  # -1 for header
        except:
            total_rows = "Unknown (file too large)"
        
        result = {
            'file_name': file_name,
            'file_size_mb': round(file_size, 2),
            'total_rows': total_rows,
            'num_columns': len(df_sample.columns),
            'columns': list(df_sample.columns),
            'dtypes': df_sample.dtypes.to_dict(),
            'sample_data': df_sample.to_dict('records'),
            'null_counts': df_sample.isnull().sum().to_dict()
        }
        
        return result
        
    except Exception as e:
        print(f"Error reading {file_name}: {e}")
        return None

# ============================================================
# EXPLORE ALL HOSP FILES
# ============================================================

print("\n" + "="*80)
print("📊 EXPLORING HOSP FOLDER")
print("="*80)

hosp_files = [
    'admissions.csv', 'd_hcpcs.csv', 'd_icd_diagnoses.csv', 'd_icd_procedures.csv',
    'd_labitems.csv', 'diagnoses_icd.csv', 'drgcodes.csv', 'emar.csv', 
    'emar_detail.csv', 'hcpcsevents.csv', 'labevents.csv', 'microbiologyevents.csv',
    'omr.csv', 'patients.csv', 'pharmacy.csv', 'poe.csv', 'poe_detail.csv',
    'prescriptions.csv', 'procedures.csv', 'procedures_icd.csv', 'provider.csv',
    'services.csv', 'transfers.csv'
]

hosp_results = {}

for file_name in hosp_files:
    file_path = os.path.join(hosp_path, file_name) if hosp_path else None
    
    if file_path and os.path.exists(file_path):
        print(f"\n📄 Reading: {file_name}...")
        result = explore_csv(file_path, file_name)
        if result:
            hosp_results[file_name] = result
            print(f"   ✓ {result['num_columns']} columns, {result['file_size_mb']} MB")
    else:
        print(f"\n⚠️ Not found: {file_name}")

# ============================================================
# EXPLORE ALL ICU FILES
# ============================================================

print("\n" + "="*80)
print("📊 EXPLORING ICU FOLDER")
print("="*80)

icu_files = [
    'caregiver.csv', 'chartevents.csv', 'd_items.csv', 'datetimeevents.csv',
    'icustays.csv', 'ingredientevents.csv', 'inputevents.csv', 'outputevents.csv',
    'procedureevents.csv'
]

icu_results = {}

for file_name in icu_files:
    file_path = os.path.join(icu_path, file_name) if icu_path else None
    
    if file_path and os.path.exists(file_path):
        print(f"\n📄 Reading: {file_name}...")
        result = explore_csv(file_path, file_name)
        if result:
            icu_results[file_name] = result
            print(f"   ✓ {result['num_columns']} columns, {result['file_size_mb']} MB")
    else:
        print(f"\n⚠️ Not found: {file_name}")

# ============================================================
# GENERATE OUTPUT SUMMARY
# ============================================================

print("\n" + "="*80)
print("📋 COMPLETE COLUMN SUMMARY")
print("="*80)

# Create a markdown-style report
report_lines = []
report_lines.append("# MIMIC-IV Dataset Column Summary\n")
report_lines.append(f"## Dataset Path: {dataset_path}\n")

# HOSP files summary
report_lines.append("\n## HOSP FILES\n")
report_lines.append("| File | Columns | Rows (approx) | Size (MB) |")
report_lines.append("|------|---------|---------------|-----------|")

for file_name, result in hosp_results.items():
    report_lines.append(f"| {file_name} | {result['num_columns']} | {result['total_rows']} | {result['file_size_mb']} |")

# ICU files summary
report_lines.append("\n## ICU FILES\n")
report_lines.append("| File | Columns | Rows (approx) | Size (MB) |")
report_lines.append("|------|---------|---------------|-----------|")

for file_name, result in icu_results.items():
    report_lines.append(f"| {file_name} | {result['num_columns']} | {result['total_rows']} | {result['file_size_mb']} |")

# Detailed column information
report_lines.append("\n## DETAILED COLUMN INFORMATION\n")

for file_name, result in {**hosp_results, **icu_results}.items():
    report_lines.append(f"\n### {file_name}\n")
    report_lines.append(f"**Columns ({result['num_columns']}):**\n")
    
    for col in result['columns']:
        dtype = result['dtypes'].get(col, 'unknown')
        report_lines.append(f"- `{col}` ({dtype})")
    
    report_lines.append(f"\n**Sample Data (first row):**\n")
    if result['sample_data']:
        sample = result['sample_data'][0]
        for key, value in list(sample.items())[:10]:  # Show first 10 columns
            report_lines.append(f"- {key}: {value}")
        if len(sample) > 10:
            report_lines.append(f"- ... and {len(sample)-10} more columns")

# ============================================================
# SAVE REPORT TO FILE
# ============================================================

report_path = os.path.join(dataset_path, "mimic_column_report.md")
with open(report_path, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

print(f"\n✅ Report saved to: {report_path}")

# ============================================================
# PRINT QUICK SUMMARY TO CONSOLE
# ============================================================

print("\n" + "="*80)
print("📊 QUICK SUMMARY (Copy and paste this for me)")
print("="*80)

print("\n📍 **Folder Structure:**")
print(f"- Dataset path: {dataset_path}")
print(f"- Hosp folder: {hosp_path}")
print(f"- ICU folder: {icu_path}")

print("\n📁 **HOSP Files Found:**")
for file_name in hosp_results.keys():
    print(f"  ✓ {file_name}")

print("\n📁 **ICU Files Found:**")
for file_name in icu_results.keys():
    print(f"  ✓ {file_name}")

print("\n🔑 **Key Tables - Column Counts:**")
key_tables = ['admissions.csv', 'patients.csv', 'diagnoses_icd.csv', 'labevents.csv', 
              'prescriptions.csv', 'icustays.csv', 'chartevents.csv']

for table in key_tables:
    if table in hosp_results:
        print(f"  - {table}: {hosp_results[table]['num_columns']} columns")
    elif table in icu_results:
        print(f"  - {table}: {icu_results[table]['num_columns']} columns")

# ============================================================
# CREATE A SIMPLE CSV SUMMARY
# ============================================================

summary_data = []
for file_name, result in {**hosp_results, **icu_results}.items():
    summary_data.append({
        'folder': 'hosp' if file_name in hosp_results else 'icu',
        'file_name': file_name,
        'num_columns': result['num_columns'],
        'columns': ', '.join(result['columns']),
        'sample_row': str(list(result['sample_data'][0].values())[:5]) if result['sample_data'] else ''
    })

summary_df = pd.DataFrame(summary_data)
summary_csv_path = os.path.join(dataset_path, "mimic_column_summary.csv")
summary_df.to_csv(summary_csv_path, index=False)
print(f"\n✅ CSV summary saved to: {summary_csv_path}")

print("\n" + "="*80)
print("🎉 COMPLETE! Please share the report file with me:")
print(f"   {report_path}")
print("\nOr copy and paste the 'QUICK SUMMARY' section above.")
print("="*80)