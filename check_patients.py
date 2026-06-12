# check_patients.py
# Run this to see REAL patient IDs from your MIMIC data

import pandas as pd
import os

HOSP_PATH = r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS\mimic-iv-clinical-database-demo-2.2\dataset\hosp"

print("="*60)
print("🔍 CHECKING REAL PATIENT IDs IN YOUR MIMIC DATA")
print("="*60)

# Load patients
patients_path = os.path.join(HOSP_PATH, 'patients.csv')
if os.path.exists(patients_path):
    patients = pd.read_csv(patients_path)
    print(f"\n✅ Loaded {len(patients)} real patients")
    print(f"\n📋 First 20 REAL Patient IDs from your MIMIC data:")
    for i, pid in enumerate(patients['subject_id'].head(20)):
        print(f"   {i+1}. Patient ID: {pid}")
    
    # Also check admissions for patients with discharge dates
    admissions_path = os.path.join(HOSP_PATH, 'admissions.csv')
    if os.path.exists(admissions_path):
        admissions = pd.read_csv(admissions_path)
        print(f"\n✅ Loaded {len(admissions)} admissions")
        
        # Find patients with valid discharge dates
        valid_patients = admissions['subject_id'].unique()[:20]
        print(f"\n📋 Sample Patient IDs from admissions (first 20):")
        for i, pid in enumerate(valid_patients):
            print(f"   {i+1}. Patient ID: {pid}")
    
else:
    print("❌ Cannot find patients.csv")

print("\n" + "="*60)
print("💡 Use these REAL patient IDs in your chatbot!")
print("="*60)