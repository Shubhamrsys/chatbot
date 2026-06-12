# ============================================================
# COMPLETE READMISSION PREDICTION PIPELINE
# For your specific MIMIC-IV structure
# ============================================================

import pandas as pd
import numpy as np
import os
from datetime import timedelta
import warnings
warnings.filterwarnings('ignore')

# Import ML libraries
import xgboost as xgb
import lightgbm as lgb
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score, confusion_matrix
from sklearn.preprocessing import LabelEncoder

# ============================================================
# STEP 1: CONFIGURE YOUR PATHS
# ============================================================

# UPDATE THESE PATHS based on your folder structure
DATASET_PATH = r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS\mimic-iv-clinical-database-demo-2.2\dataset"
HOSP_PATH = os.path.join(DATASET_PATH, "hosp")
ICU_PATH = os.path.join(DATASET_PATH, "icu")

print("="*70)
print("🏥 MIMIC-IV READMISSION PREDICTION PIPELINE")
print("="*70)
print(f"📁 Hosp path: {HOSP_PATH}")
print(f"📁 ICU path: {ICU_PATH}")

# ============================================================
# STEP 2: LOAD ALL REQUIRED TABLES
# ============================================================

def load_mimic_tables():
    """Load all necessary MIMIC-IV tables"""
    
    print("\n📂 Loading MIMIC-IV tables...")
    
    tables = {}
    
    # Hosp tables
    tables['admissions'] = pd.read_csv(os.path.join(HOSP_PATH, 'admissions.csv'))
    tables['patients'] = pd.read_csv(os.path.join(HOSP_PATH, 'patients.csv'))
    tables['diagnoses_icd'] = pd.read_csv(os.path.join(HOSP_PATH, 'diagnoses_icd.csv'))
    tables['labevents'] = pd.read_csv(os.path.join(HOSP_PATH, 'labevents.csv'))
    tables['prescriptions'] = pd.read_csv(os.path.join(HOSP_PATH, 'prescriptions.csv'))
    tables['transfers'] = pd.read_csv(os.path.join(HOSP_PATH, 'transfers.csv'))
    tables['services'] = pd.read_csv(os.path.join(HOSP_PATH, 'services.csv'))
    
    # ICU tables
    tables['icustays'] = pd.read_csv(os.path.join(ICU_PATH, 'icustays.csv'))
    
    print(f"   ✓ Loaded {len(tables)} tables")
    print(f"   Admissions: {len(tables['admissions']):,} rows")
    print(f"   Patients: {len(tables['patients']):,} rows")
    print(f"   Diagnoses: {len(tables['diagnoses_icd']):,} rows")
    print(f"   Lab events: {len(tables['labevents']):,} rows")
    print(f"   Prescriptions: {len(tables['prescriptions']):,} rows")
    
    return tables

# ============================================================
# STEP 3: PREPARE COHORT AND FEATURES
# ============================================================

def prepare_cohort(tables):
    """
    Create the modeling cohort with features
    """
    
    print("\n🔧 Preparing cohort and features...")
    
    # Get admissions
    admissions = tables['admissions'].copy()
    patients = tables['patients'].copy()
    
    # Convert date columns to datetime (MIMIC-IV has shifted dates, but relative ordering is preserved)
    date_cols = ['admittime', 'dischtime']
    for col in date_cols:
        if col in admissions.columns:
            admissions[col] = pd.to_datetime(admissions[col], errors='coerce')
    
    # Calculate age at admission
    patients['anchor_year'] = patients['anchor_year'].astype(float)
    admissions['admit_year'] = admissions['admittime'].dt.year
    
    # Merge age
    admissions = admissions.merge(patients[['subject_id', 'anchor_age', 'anchor_year', 'gender']], 
                                   on='subject_id', how='left')
    
    # Calculate age (using anchor_age + difference in years)
    admissions['age'] = admissions['anchor_age'] + (admissions['admit_year'] - admissions['anchor_year'])
    admissions['age'] = admissions['age'].clip(18, 120)  # Cap at reasonable values
    
    print(f"   Patients with age: {admissions['age'].notna().sum():,}")
    
    # Filter to valid admissions (with discharge time)
    admissions = admissions[admissions['dischtime'].notna()]
    print(f"   Valid admissions (with discharge): {len(admissions):,}")
    
    # Create 30-day readmission outcome
    print("\n📊 Creating 30-day readmission outcome...")
    
    # Sort by subject_id and admittime
    admissions = admissions.sort_values(['subject_id', 'admittime'])
    
    # Create next admission time for each patient
    admissions['next_admittime'] = admissions.groupby('subject_id')['admittime'].shift(-1)
    
    # Calculate days to next admission
    admissions['days_to_next_admit'] = (admissions['next_admittime'] - admissions['dischtime']).dt.days
    
    # Create readmission flag (unplanned readmission within 30 days)
    admissions['readmit_30d_flag'] = (
        (admissions['days_to_next_admit'].notna()) & 
        (admissions['days_to_next_admit'] <= 30) &
        (admissions['days_to_next_admit'] >= 0)
    ).astype(int)
    
    # Exclude patients with no follow-up time (last admission)
    admissions = admissions[admissions['next_admittime'].notna() | (admissions['readmit_30d_flag'] == 0)]
    
    print(f"   Overall readmission rate: {admissions['readmit_30d_flag'].mean()*100:.1f}%")
    print(f"   Readmissions: {admissions['readmit_30d_flag'].sum():,}")
    print(f"   Non-readmissions: {(~admissions['readmit_30d_flag'].astype(bool)).sum():,}")
    
    return admissions

# ============================================================
# STEP 4: EXTRACT FEATURES
# ============================================================

def extract_features(tables, admissions):
    """
    Extract all features for each admission
    """
    
    print("\n🔧 Extracting features...")
    
    features_list = []
    
    for idx, (_, admission) in enumerate(admissions.iterrows()):
        if idx % 5000 == 0:
            print(f"   Processing admission {idx}/{len(admissions)}...")
        
        subject_id = admission['subject_id']
        hadm_id = admission['hadm_id']
        admittime = admission['admittime']
        
        # Initialize feature dict
        feat = {
            'hadm_id': hadm_id,
            'subject_id': subject_id,
            'readmit_30d_flag': admission['readmit_30d_flag']
        }
        
        # 1. DEMOGRAPHICS
        feat['age'] = admission['age']
        feat['gender'] = 1 if admission['gender'] == 'M' else 0 if admission['gender'] == 'F' else -1
        
        # Insurance type (categorical)
        if pd.notna(admission['insurance']):
            insurance_map = {'Medicare': 1, 'Medicaid': 2, 'Private': 3, 'Self Pay': 4}
            feat['insurance'] = insurance_map.get(admission['insurance'], 0)
        else:
            feat['insurance'] = 0
        
        # 2. PRIOR UTILIZATION (last 12 months)
        prior_admissions = admissions[
            (admissions['subject_id'] == subject_id) & 
            (admissions['dischtime'] < admittime) &
            (admissions['dischtime'] >= admittime - pd.Timedelta(days=365))
        ]
        
        feat['prior_admissions_12m'] = len(prior_admissions)
        feat['prior_ed_visits_12m'] = len(prior_admissions[prior_admissions['admission_type'] == 'EMERGENCY'])
        
        if len(prior_admissions) > 0:
            # Average length of stay from prior admissions
            prior_los = (prior_admissions['dischtime'] - prior_admissions['admittime']).dt.total_seconds() / 3600 / 24
            feat['avg_los_days_prior'] = prior_los.mean()
            
            # Days since last visit
            last_discharge = prior_admissions['dischtime'].max()
            feat['days_since_last_visit'] = (admittime - last_discharge).days
        else:
            feat['avg_los_days_prior'] = 0
            feat['days_since_last_visit'] = 365  # No prior visits
        
        # 3. COMORBIDITIES (from diagnoses)
        diagnoses = tables['diagnoses_icd'][tables['diagnoses_icd']['hadm_id'] == hadm_id]
        
        if len(diagnoses) > 0:
            feat['condition_count'] = len(diagnoses)
            
            # Disease flags (ICD-9 and ICD-10)
            icd_codes = diagnoses['icd_code'].astype(str).tolist()
            icd_codes_str = ' '.join(icd_codes)
            
            feat['diabetes_flag'] = 1 if any(code.startswith(('250', 'E10', 'E11')) for code in icd_codes) else 0
            feat['hypertension_flag'] = 1 if any(code.startswith(('401', 'I10', 'I11')) for code in icd_codes) else 0
            feat['heart_failure_flag'] = 1 if any(code.startswith(('428', 'I50')) for code in icd_codes) else 0
            feat['ckd_flag'] = 1 if any(code.startswith(('585', 'N18')) for code in icd_codes) else 0
            feat['copd_flag'] = 1 if any(code.startswith(('490', '491', '492', '496', 'J44')) for code in icd_codes) else 0
        else:
            feat['condition_count'] = 0
            feat['diabetes_flag'] = 0
            feat['hypertension_flag'] = 0
            feat['heart_failure_flag'] = 0
            feat['ckd_flag'] = 0
            feat['copd_flag'] = 0
        
        # 4. ADMISSION TYPE
        feat['admission_type_emergency'] = 1 if admission['admission_type'] == 'EMERGENCY' else 0
        
        # 5. DISCHARGE LOCATION (to SNF/rehab)
        discharge = str(admission['discharge_location']).lower() if pd.notna(admission['discharge_location']) else ''
        feat['discharge_disposition_snf'] = 1 if any(x in discharge for x in ['snf', 'rehab', 'skilled', 'nursing']) else 0
        
        # 6. ICU FLAG
        icu_stays = tables['icustays'][tables['icustays']['hadm_id'] == hadm_id]
        feat['icu_flag'] = 1 if len(icu_stays) > 0 else 0
        
        # 7. LAB VALUES (most recent before admission)
        labs = tables['labevents'][tables['labevents']['hadm_id'] == hadm_id]
        
        if len(labs) > 0:
            # Get most recent labs
            labs = labs[labs['charttime'].notna()]
            if len(labs) > 0:
                labs['charttime'] = pd.to_datetime(labs['charttime'], errors='coerce')
                labs = labs[labs['charttime'] <= admittime]
                latest_labs = labs.sort_values('charttime', ascending=False).drop_duplicates('itemid')
                
                # Extract specific lab values (using itemid mapping)
                lab_map = {
                    50983: 'creatinine', 50893: 'creatinine', 50889: 'creatinine',
                    50809: 'glucose', 50931: 'glucose',
                    50813: 'hemoglobin', 51265: 'hemoglobin',
                    50971: 'sodium', 50824: 'sodium',
                    51144: 'hba1c', 51237: 'hba1c', 51301: 'hba1c'
                }
                
                for itemid, lab_name in lab_map.items():
                    lab_val = latest_labs[latest_labs['itemid'] == itemid]['valuenum'].values
                    if len(lab_val) > 0 and pd.notna(lab_val[0]):
                        feat[lab_name] = lab_val[0]
                    else:
                        feat[lab_name] = np.nan
                
                # Count abnormal labs
                abnormal_count = 0
                for _, lab in latest_labs.iterrows():
                    flag = str(lab.get('flag', '')).lower() if pd.notna(lab.get('flag')) else ''
                    if 'abnormal' in flag or flag in ['h', 'hh', 'l', 'll']:
                        abnormal_count += 1
                feat['abnormal_lab_count'] = abnormal_count
            else:
                feat['abnormal_lab_count'] = 0
        else:
            feat['abnormal_lab_count'] = 0
        
        # 8. MEDICATIONS (count active medications)
        meds = tables['prescriptions'][tables['prescriptions']['hadm_id'] == hadm_id]
        feat['active_med_count'] = len(meds)
        feat['polypharmacy_flag'] = 1 if len(meds) >= 5 else 0
        
        # High-risk medication flag
        high_risk_drugs = ['insulin', 'warfarin', 'furosemide', 'digoxin', 'clopidogrel']
        med_names = ' '.join(meds['drug'].astype(str).str.lower().fillna(''))
        feat['high_risk_med_flag'] = 1 if any(drug in med_names for drug in high_risk_drugs) else 0
        
        features_list.append(feat)
    
    features_df = pd.DataFrame(features_list)
    
    # Fill missing values
    numeric_cols = features_df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        features_df[col] = features_df[col].fillna(features_df[col].median())
    
    print(f"\n   Features extracted: {len(features_df)} admissions")
    print(f"   Feature columns: {len(features_df.columns)}")
    
    return features_df

# ============================================================
# STEP 5: TRAIN MODEL
# ============================================================

def train_model(df):
    """
    Train XGBoost model for readmission prediction
    """
    
    print("\n🤖 Training model...")
    
    # Define features (exclude identifiers and target)
    exclude_cols = ['hadm_id', 'subject_id', 'readmit_30d_flag']
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_cols]
    y = df['readmit_30d_flag']
    
    print(f"   Features: {len(feature_cols)}")
    print(f"   Class distribution: {y.value_counts().to_dict()}")
    
    # Split data
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"   Training set: {len(X_train)}")
    print(f"   Validation set: {len(X_val)}")
    
    # Calculate class weight
    scale_pos_weight = (len(y_train) - y_train.sum()) / y_train.sum()
    
    # Train XGBoost
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        eval_metric='auc'
    )
    
    model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
    
    # Predict
    y_pred_proba = model.predict_proba(X_val)[:, 1]
    y_pred = (y_pred_proba > 0.5).astype(int)
    
    # Evaluate
    auc = roc_auc_score(y_val, y_pred_proba)
    auprc = average_precision_score(y_val, y_pred_proba)
    f1 = f1_score(y_val, y_pred)
    
    print(f"\n   Validation Results:")
    print(f"   AUC: {auc:.4f}")
    print(f"   AUPRC: {auprc:.4f}")
    print(f"   F1 Score: {f1:.4f}")
    
    # Feature importance
    importance_df = pd.DataFrame({
        'feature': feature_cols,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n   Top 10 Most Important Features:")
    for i, row in importance_df.head(10).iterrows():
        print(f"   {row['feature']}: {row['importance']:.4f}")
    
    return model, X_val, y_val, y_pred_proba, importance_df

# ============================================================
# STEP 6: CREATE RISK TIERS
# ============================================================

def create_risk_tiers(df, predictions):
    """
    Create High/Medium/Low risk tiers
    """
    
    low_threshold = np.percentile(predictions, 33)
    high_threshold = np.percentile(predictions, 67)
    
    risk_tiers = []
    for pred in predictions:
        if pred < low_threshold:
            risk_tiers.append('Low')
        elif pred < high_threshold:
            risk_tiers.append('Medium')
        else:
            risk_tiers.append('High')
    
    print(f"\n🎯 Risk Tier Thresholds:")
    print(f"   Low: < {low_threshold:.3f}")
    print(f"   Medium: {low_threshold:.3f} - {high_threshold:.3f}")
    print(f"   High: > {high_threshold:.3f}")
    
    # Show actual readmission rates by tier
    df['risk_tier'] = risk_tiers
    tier_summary = df.groupby('risk_tier').agg({
        'readmit_30d_flag': ['count', 'mean']
    }).round(3)
    tier_summary.columns = ['Count', 'Actual Readmission Rate']
    
    print("\n   Risk Tier Performance:")
    print(tier_summary)
    
    return risk_tiers, tier_summary

# ============================================================
# STEP 7: MAIN PIPELINE
# ============================================================

def main():
    """Run the complete pipeline"""
    
    # Load data
    tables = load_mimic_tables()
    
    # Prepare cohort
    admissions = prepare_cohort(tables)
    
    # Extract features
    features_df = extract_features(tables, admissions)
    
    # Save features
    features_df.to_csv('mimic_features.csv', index=False)
    print(f"\n💾 Saved features to: mimic_features.csv")
    
    # Train model
    model, X_val, y_val, predictions, importance = train_model(features_df)
    
    # Create risk tiers
    val_df = X_val.copy()
    val_df['readmit_30d_flag'] = y_val.values
    risk_tiers, tier_summary = create_risk_tiers(val_df, predictions)
    
    # Save model
    model.save_model('readmission_model.json')
    print(f"\n💾 Saved model to: readmission_model.json")
    
    # Save importance
    importance.to_csv('feature_importance.csv', index=False)
    
    # Create output with predictions
    output_df = X_val.copy()
    output_df['predicted_risk'] = predictions
    output_df['risk_tier'] = risk_tiers
    output_df['actual_readmission'] = y_val.values
    output_df.to_csv('predictions.csv', index=False)
    
    print(f"\n✅ Pipeline complete!")
    print(f"   Output files: predictions.csv, feature_importance.csv, readmission_model.json")
    
    return model, features_df, importance

# ============================================================
# RUN THE PIPELINE
# ============================================================

if __name__ == "__main__":
    model, features, importance = main()