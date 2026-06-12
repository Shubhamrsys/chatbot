# Complete feature list organized by category

demographic_features = [
    'age',                    # From patients table
    'gender',                 # M/F
    'insurance',              # Insurance type
    'language',               # Language preference (health literacy proxy)
    'marital_status'          # Social support proxy
]

utilization_features = [
    'prior_admissions_12m',   # Count of hospitalizations in last year
    'prior_admissions_6m',    # More recent trend
    'prior_ed_visits_12m',    # ER utilization pattern
    'prior_ed_visits_6m',     # Acceleration signal
    'avg_los_days_prior',     # Average length of stay from historical admissions
    'days_since_last_visit'   # Recency signal (recent or disengaged)
]

clinical_features = [
    'condition_count',                # Number of active diagnoses
    'charlson_comorbidity_index',     # Weighted comorbidity score
    'diabetes_flag',
    'hypertension_flag',
    'heart_failure_flag',
    'ckd_flag',
    'copd_flag',
    'admission_type_emergency',       # Emergency vs elective
    'discharge_disposition_snf'       # Discharged to skilled nursing facility
]

lab_features = [
    'creatinine',              # Kidney function
    'egfr',                    # Estimated GFR (calculated)
    'hba1c',                   # Diabetes control (3-month average)
    'hba1c_uncontrolled_flag', # >9%
    'hemoglobin',              # Anemia
    'sodium',                  # Hyponatremia risk
    'nt_probnp',               # Heart failure marker
    'wbc',                     # Infection marker
    'abnormal_lab_count',      # Count of abnormals in last 12 months
    'days_since_last_lab'      # Care engagement signal
]

medication_features = [
    'active_med_count',                     # Polypharmacy
    'polypharmacy_flag',                    # 5+ medications
    'high_risk_med_flag',                   # Insulin, warfarin, diuretics
    'on_diabetes_med',                      # From prescriptions table
    'on_hypertension_med',
    'on_cardiac_med',
    'days_since_last_prescription'
]

# Note: SDOH features are limited in MIMIC-IV (only insurance, language, marital status)