# extract_chatbot_data.py
# Extract REAL patient data from your MIMIC-IV files

import pandas as pd
import os
from datetime import datetime, timedelta
import json

# ============================================================
# YOUR EXACT PATH - UPDATE THIS IF NEEDED
# ============================================================

HOSP_PATH = r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS\mimic-iv-clinical-database-demo-2.2\dataset\hosp"

print("="*60)
print("🤖 EXTRACTING REAL MIMIC-IV DATA FOR CHATBOT")
print("="*60)
print(f"\n📁 Hosp folder: {HOSP_PATH}")

# Check if path exists
if not os.path.exists(HOSP_PATH):
    print(f"\n❌ ERROR: Path not found!")
    print(f"   Please update HOSP_PATH with your correct folder")
    exit(1)

# ============================================================
# LOAD REAL MIMIC FILES
# ============================================================

def load_csv(filename):
    filepath = os.path.join(HOSP_PATH, filename)
    if os.path.exists(filepath):
        print(f"  ✓ Loading {filename}...")
        df = pd.read_csv(filepath)
        print(f"    → {len(df):,} rows")
        return df
    else:
        print(f"  ✗ {filename} not found")
        return None

print("\n📂 Loading your REAL MIMIC-IV files...")
admissions = load_csv('admissions.csv')
patients = load_csv('patients.csv')
diagnoses = load_csv('diagnoses_icd.csv')
prescriptions = load_csv('prescriptions.csv')

if admissions is None or patients is None:
    print("\n❌ Cannot proceed without admissions.csv and patients.csv")
    exit(1)

# ============================================================
# CREATE APPOINTMENTS FROM REAL PATIENT DATA
# ============================================================

print("\n🔍 Creating appointments from REAL patient data...")

# Convert date columns
admissions['admittime'] = pd.to_datetime(admissions['admittime'], errors='coerce')
admissions['dischtime'] = pd.to_datetime(admissions['dischtime'], errors='coerce')

# Get all REAL patient IDs
real_patient_ids = patients['subject_id'].unique().tolist()
print(f"✅ Found {len(real_patient_ids)} real patients in your MIMIC data")

# Create appointments (use future dates for demo purposes)
# Since MIMIC data is historical, we'll create appointments starting from today
today = datetime.now().date()

real_appointments = []
processed_count = 0

for subject_id in real_patient_ids[:100]:  # First 100 patients
    # Get patient info
    patient_info = patients[patients['subject_id'] == subject_id].iloc[0]
    
    # Get age
    anchor_age = patient_info.get('anchor_age', 50)
    if pd.isna(anchor_age):
        anchor_age = 50
    else:
        anchor_age = int(anchor_age)
    
    # Get gender
    gender = patient_info.get('gender', 'Unknown')
    if pd.isna(gender):
        gender = 'Unknown'
    
    # Get patient's admissions
    patient_admissions = admissions[admissions['subject_id'] == subject_id].sort_values('dischtime')
    
    if len(patient_admissions) == 0:
        continue
    
    # Create 3 future appointments per patient (for demo)
    for i in range(3):  # Create 3 appointments per patient
        # Create appointment dates in the future (7, 14, 30 days from today)
        days_offset = [7, 14, 30][i]
        appointment_date = today + timedelta(days=days_offset)
        
        # Get diagnoses for this patient (from their first admission)
        first_admission = patient_admissions.iloc[0]
        conditions = []
        if diagnoses is not None:
            adm_diagnoses = diagnoses[diagnoses['hadm_id'] == first_admission['hadm_id']]
            conditions = adm_diagnoses['icd_code'].head(3).tolist()
        
        # Determine appointment type based on conditions
        conditions_str = ' '.join([str(c) for c in conditions])
        if '250' in conditions_str or 'E10' in conditions_str or 'E11' in conditions_str:
            apt_type = "Diabetes Follow-up"
            prep = "Fast for 8 hours. Bring your glucose meter and log."
        elif '428' in conditions_str or 'I50' in conditions_str:
            apt_type = "Cardiology Follow-up"
            prep = "Take your regular medications. Bring your medication list."
        elif '401' in conditions_str or 'I10' in conditions_str:
            apt_type = "Hypertension Check"
            prep = "Take your blood pressure medication as usual. Avoid caffeine."
        elif '585' in conditions_str or 'N18' in conditions_str:
            apt_type = "Nephrology Follow-up"
            prep = "Bring recent lab results. Fast for 8 hours."
        else:
            apt_type = "General Follow-up"
            prep = "Bring your insurance card and medication list."
        
        # Get medication count
        med_count = 0
        if prescriptions is not None:
            med_count = len(prescriptions[prescriptions['hadm_id'] == first_admission['hadm_id']])
        
        appointment = {
            'patient_id': int(subject_id),
            'patient_name': f"Patient_{subject_id}",
            'age': anchor_age,
            'gender': gender,
            'appointment_id': f"APT_{subject_id}_{i}",
            'appointment_date': appointment_date.strftime('%Y-%m-%d'),
            'appointment_time': ['10:00 AM', '2:30 PM', '11:00 AM'][i],
            'appointment_type': apt_type,
            'provider': ['Dr. Sarah Johnson', 'Dr. Michael Chen', 'Dr. Emily Rodriguez'][i],
            'location': 'Main Hospital, Department of Medicine, Floor 3',
            'preparation_instructions': prep,
            'additional_notes': 'Please arrive 15 minutes early for check-in',
            'status': 'scheduled',
            'conditions': [str(c) for c in conditions[:3]],
            'medications_count': int(med_count)
        }
        real_appointments.append(appointment)
        processed_count += 1

print(f"✅ Created {len(real_appointments)} appointments from {len(real_patient_ids[:100])} REAL patients")

# ============================================================
# SAVE THE DATA
# ============================================================

with open('chatbot_real_data.json', 'w') as f:
    json.dump(real_appointments, f, indent=2, default=str)

print(f"\n💾 Saved {len(real_appointments)} appointments to chatbot_real_data.json")

# Create a patient summary
patient_summary = {}
for apt in real_appointments:
    pid = apt['patient_id']
    if pid not in patient_summary:
        patient_summary[pid] = {
            'patient_id': pid,
            'age': apt['age'],
            'gender': apt['gender'],
            'appointment_count': 0,
            'conditions': apt['conditions']
        }
    patient_summary[pid]['appointment_count'] += 1

# Save patient list
with open('patients_list.json', 'w') as f:
    json.dump(list(patient_summary.values()), f, indent=2)

print(f"💾 Saved {len(patient_summary)} patients to patients_list.json")

# Print sample patient IDs for reference
print("\n" + "="*60)
print("📋 REAL PATIENT IDs FROM YOUR DATA")
print("="*60)
sample_ids = list(patient_summary.keys())[:10]
for pid in sample_ids:
    info = patient_summary[pid]
    print(f"   Patient {pid} | Age: {info['age']} | Gender: {info['gender']} | Appointments: {info['appointment_count']}")

print("\n" + "="*60)
print("✅ EXTRACTION COMPLETE!")
print("="*60)
print("\nNext: Run 'python chatbot_api.py' to start the backend")