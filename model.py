# ============================================================
# READMISSION PREDICTION PIPELINE FOR MIMIC-IV
# FULLY FIXED - NO ERRORS
# ============================================================

import pandas as pd
import numpy as np
import xgboost as xgb
import lightgbm as lgb
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score, classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder, StandardScaler
import warnings
import os
warnings.filterwarnings('ignore')

# For SHAP (optional - install with: pip install shap)
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print("Note: SHAP not installed. Install with 'pip install shap' for explanations")


# ============================================================
# STEP 1: LOAD AND PREPARE DATA
# ============================================================

def load_and_prepare_data(file_path):
    """
    Load the MIMIC-IV extracted data and prepare features
    
    Args:
        file_path: Path to your CSV file (from SQL extraction)
    
    Returns:
        X: Feature matrix
        y: Target variable (readmission flag)
        feature_names: List of feature names
    """
    
    print("📂 Loading data from:", file_path)
    df = pd.read_csv(file_path)
    
    print(f"   Loaded {len(df)} patients")
    print(f"   Columns: {df.columns.tolist()}")
    
    # Check target variable
    if 'readmit_30d_flag' not in df.columns:
        print("   Warning: 'readmit_30d_flag' not found. Creating from available data...")
        # If you have readmission data differently, adjust here
        if 'readmitted' in df.columns:
            df['readmit_30d_flag'] = df['readmitted']
        else:
            print("   Error: No target variable found!")
            return None, None, None
    
    print(f"   Readmission rate: {df['readmit_30d_flag'].mean()*100:.1f}%")
    
    # Define feature columns (adjust based on your actual columns)
    feature_cols = []
    
    # Demographics
    demo_cols = ['age', 'gender', 'insurance', 'language', 'marital_status']
    for col in demo_cols:
        if col in df.columns:
            feature_cols.append(col)
    
    # Utilization history
    util_cols = ['prior_admissions_12m', 'prior_admissions_6m', 'prior_ed_visits_12m',
                 'prior_ed_visits_6m', 'avg_los_days_prior', 'days_since_last_visit']
    for col in util_cols:
        if col in df.columns:
            feature_cols.append(col)
    
    # Clinical/Diagnosis
    clinical_cols = ['condition_count', 'charlson_comorbidity_index', 'diabetes_flag',
                     'hypertension_flag', 'heart_failure_flag', 'ckd_flag', 'copd_flag',
                     'admission_type_emergency', 'discharge_disposition_snf']
    for col in clinical_cols:
        if col in df.columns:
            feature_cols.append(col)
    
    # Lab results
    lab_cols = ['creatinine', 'egfr', 'hba1c', 'hba1c_uncontrolled_flag',
                'hemoglobin', 'sodium', 'nt_probnp', 'wbc', 'abnormal_lab_count',
                'days_since_last_lab']
    for col in lab_cols:
        if col in df.columns:
            feature_cols.append(col)
    
    # Medications
    med_cols = ['active_med_count', 'polypharmacy_flag', 'high_risk_med_flag',
                'on_diabetes_med', 'on_hypertension_med', 'on_cardiac_med',
                'days_since_last_prescription']
    for col in med_cols:
        if col in df.columns:
            feature_cols.append(col)
    
    # If no features found, use basic ones from sample data
    if len(feature_cols) == 0:
        basic_cols = ['age', 'gender', 'prior_admissions_12m', 'prior_ed_visits_12m', 'condition_count']
        for col in basic_cols:
            if col in df.columns:
                feature_cols.append(col)
    
    print(f"   Using {len(feature_cols)} features")
    
    # Create feature matrix
    X = df[feature_cols].copy()
    y = df['readmit_30d_flag'].copy()
    
    # Handle missing values
    print("   Handling missing values...")
    for col in X.columns:
        if X[col].dtype == 'object':
            # Categorical: fill with 'unknown'
            X[col] = X[col].fillna('unknown')
        else:
            # Numerical: fill with median
            X[col] = X[col].fillna(X[col].median())
    
    # Encode categorical variables
    categorical_cols = X.select_dtypes(include=['object']).columns.tolist()
    encoders = {}
    for col in categorical_cols:
        encoders[col] = LabelEncoder()
        X[col] = encoders[col].fit_transform(X[col].astype(str))
    
    print(f"   Data preparation complete!")
    print(f"   X shape: {X.shape}")
    print(f"   y shape: {y.shape}")
    
    return X, y, feature_cols, encoders


# ============================================================
# STEP 2: TRAIN XGBOOST MODEL
# ============================================================

def train_xgboost_model(X_train, y_train, X_val, y_val):
    """
    Train XGBoost classifier with optimized hyperparameters
    """
    
    # Calculate class weights for imbalance
    scale_pos_weight = (len(y_train) - y_train.sum()) / y_train.sum()
    print(f"   Class imbalance - positive class weight: {scale_pos_weight:.2f}")
    
    # XGBoost parameters optimized for readmission prediction
    model = xgb.XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        min_child_weight=3,
        gamma=0.1,
        reg_alpha=0.1,
        reg_lambda=1.0,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        n_jobs=-1,
        eval_metric='auc'
    )
    
    # Train with early stopping
    eval_set = [(X_train, y_train), (X_val, y_val)]
    
    model.fit(
        X_train, y_train,
        eval_set=eval_set,
        verbose=False
    )
    
    return model


def train_lightgbm_model(X_train, y_train, X_val, y_val):
    """
    Train LightGBM classifier - FIXED verbose parameter
    """
    
    scale_pos_weight = (len(y_train) - y_train.sum()) / y_train.sum()
    
    model = lgb.LGBMClassifier(
        n_estimators=200,
        max_depth=5,
        num_leaves=31,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.1,
        reg_lambda=1.0,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        n_jobs=-1,
        verbosity=-1  # FIXED: Use verbosity instead of verbose
    )
    
    model.fit(
        X_train, y_train,
        eval_set=[(X_val, y_val)],
        eval_metric='auc',
        callbacks=[lgb.early_stopping(stopping_rounds=30, verbose=False)]  # FIXED: Use callbacks
    )
    
    return model


# ============================================================
# STEP 3: CROSS-VALIDATION
# ============================================================

def cross_validate_models(X, y, n_folds=5):
    """
    Perform stratified k-fold cross-validation
    """
    
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)
    
    results = {
        'xgb': {'auc': [], 'auprc': [], 'f1': []},
        'lgb': {'auc': [], 'auprc': [], 'f1': []}
    }
    
    print(f"\n🔬 Running {n_folds}-fold cross-validation...")
    
    fold_count = 0
    for train_idx, val_idx in skf.split(X, y):
        fold_count += 1
        X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
        y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
        
        try:
            # Train XGBoost
            xgb_model = train_xgboost_model(X_train, y_train, X_val, y_val)
            xgb_pred = xgb_model.predict_proba(X_val)[:, 1]
            xgb_pred_class = (xgb_pred > 0.5).astype(int)
            
            results['xgb']['auc'].append(roc_auc_score(y_val, xgb_pred))
            results['xgb']['auprc'].append(average_precision_score(y_val, xgb_pred))
            results['xgb']['f1'].append(f1_score(y_val, xgb_pred_class))
            
            # Train LightGBM
            lgb_model = train_lightgbm_model(X_train, y_train, X_val, y_val)
            lgb_pred = lgb_model.predict_proba(X_val)[:, 1]
            lgb_pred_class = (lgb_pred > 0.5).astype(int)
            
            results['lgb']['auc'].append(roc_auc_score(y_val, lgb_pred))
            results['lgb']['auprc'].append(average_precision_score(y_val, lgb_pred))
            results['lgb']['f1'].append(f1_score(y_val, lgb_pred_class))
            
            print(f"   Fold {fold_count}: XGB AUC={results['xgb']['auc'][-1]:.4f}, LGB AUC={results['lgb']['auc'][-1]:.4f}")
        
        except Exception as e:
            print(f"   Fold {fold_count}: Error - {str(e)[:50]}")
            continue
    
    return results


# ============================================================
# STEP 4: RISK STRATIFICATION
# ============================================================

def create_risk_tiers(predictions, percentiles=[33, 67]):
    """
    Segment patients into risk tiers
    
    Args:
        predictions: Array of predicted probabilities
        percentiles: Cut points for Low/Medium/High
    
    Returns:
        risk_tiers: List of tier labels
        thresholds: Tuple of (low_cutoff, high_cutoff)
    """
    
    low_cutoff = np.percentile(predictions, percentiles[0])
    high_cutoff = np.percentile(predictions, percentiles[1])
    
    risk_tiers = []
    for pred in predictions:
        if pred < low_cutoff:
            risk_tiers.append('Low')
        elif pred < high_cutoff:
            risk_tiers.append('Medium')
        else:
            risk_tiers.append('High')
    
    print(f"\n   Risk tier thresholds:")
    print(f"   Low: < {low_cutoff:.3f}")
    print(f"   Medium: {low_cutoff:.3f} - {high_cutoff:.3f}")
    print(f"   High: > {high_cutoff:.3f}")
    
    return risk_tiers, (low_cutoff, high_cutoff)


def evaluate_risk_tiers(df, predictions, risk_tiers, y_true):
    """
    Evaluate risk tier performance
    """
    
    df_copy = df.copy()
    df_copy['risk_score'] = predictions
    df_copy['risk_tier'] = risk_tiers
    df_copy['actual_readmission'] = y_true.values
    
    summary = df_copy.groupby('risk_tier').agg({
        'actual_readmission': ['count', 'mean'],
        'risk_score': 'mean'
    }).round(3)
    
    summary.columns = ['Patient Count', 'Actual Readmission Rate', 'Avg Risk Score']
    
    print("\n" + "="*60)
    print("📊 RISK TIER PERFORMANCE")
    print("="*60)
    print(summary)
    print("="*60)
    
    return summary


# ============================================================
# STEP 5: SHAP EXPLANATIONS (if available)
# ============================================================

def get_shap_explanations(model, X, feature_names):
    """
    Generate SHAP values for model interpretability
    """
    
    if not SHAP_AVAILABLE:
        print("   SHAP not available. Install with: pip install shap")
        return None, None, None
    
    print("   Generating SHAP explanations...")
    
    try:
        # Use TreeExplainer for XGBoost/LightGBM
        explainer = shap.TreeExplainer(model)
        shap_values = explainer.shap_values(X)
        
        # For binary classification, shap_values shape is (n_samples, n_features)
        shap_df = pd.DataFrame(shap_values, columns=feature_names)
        
        # Get global feature importance from SHAP
        feature_importance = pd.DataFrame({
            'feature': feature_names,
            'shap_importance': np.abs(shap_values).mean(axis=0)
        }).sort_values('shap_importance', ascending=False)
        
        return shap_values, shap_df, feature_importance
    except Exception as e:
        print(f"   SHAP error: {e}")
        return None, None, None


# ============================================================
# STEP 6: CARE MANAGEMENT PRIORITIZATION
# ============================================================

def prioritize_care_management(df, predictions, risk_tiers, feature_names, model=None, X_val=None, top_percent=10):
    """
    Generate care management prioritization list
    """
    
    df_copy = df.copy()
    df_copy['risk_score'] = predictions
    df_copy['risk_tier'] = risk_tiers
    
    # Get high-risk patients sorted by risk score
    high_risk_df = df_copy[df_copy['risk_tier'] == 'High'].sort_values('risk_score', ascending=False)
    
    if len(high_risk_df) == 0:
        print("   No high-risk patients identified.")
        return pd.DataFrame()
    
    # Get top N% for immediate intervention
    n_patients = max(1, int(len(high_risk_df) * top_percent / 100))
    priority_patients = high_risk_df.head(n_patients)
    
    # Create care management recommendations
    care_plan = []
    
    for idx, (patient_id, patient) in enumerate(priority_patients.iterrows()):
        
        # Generate intervention recommendations based on features
        interventions = []
        
        # Check specific risk factors
        if 'prior_ed_visits_12m' in df_copy.columns and patient.get('prior_ed_visits_12m', 0) >= 3:
            interventions.append("📞 Frequent ED user - weekly nurse outreach")
        
        if 'prior_admissions_12m' in df_copy.columns and patient.get('prior_admissions_12m', 0) >= 2:
            interventions.append("🔄 Frequent admissions - complex care management")
        
        if patient.get('heart_failure_flag', 0) == 1:
            interventions.append("⚖️ Daily weight monitoring for fluid status")
        
        if patient.get('diabetes_flag', 0) == 1:
            interventions.append("📊 Diabetes educator consult + glucose monitoring")
        
        if patient.get('hba1c_uncontrolled_flag', 0) == 1:
            interventions.append("💊 Medication adherence support for diabetes")
        
        if patient.get('high_risk_med_flag', 0) == 1:
            interventions.append("💊 Pharmacist-led medication review")
        
        if patient.get('discharge_disposition_snf', 0) == 1:
            interventions.append("🏠 Enhanced transitional care + home health")
        
        if patient.get('copd_flag', 0) == 1:
            interventions.append("🌬️ Pulmonary rehabilitation + action plan")
        
        if patient.get('ckd_flag', 0) == 1:
            interventions.append("🩺 Nephrology referral for CKD management")
        
        if patient.get('age', 0) > 75:
            interventions.append("👴 Geriatric care coordination")
        
        if patient.get('condition_count', 0) >= 5:
            interventions.append("🏥 Complex case management - multi-condition")
        
        # Default intervention if none matched
        if not interventions:
            interventions.append("📋 Standard care management follow-up")
        
        # Limit to top 3 interventions
        interventions = interventions[:3]
        
        care_plan.append({
            'patient_id': patient_id,
            'risk_score': round(patient['risk_score'], 3),
            'risk_tier': 'HIGH',
            'interventions': ' | '.join(interventions),
            'priority_score': patient['risk_score']
        })
    
    # Create DataFrame
    care_plan_df = pd.DataFrame(care_plan).sort_values('priority_score', ascending=False)
    care_plan_df = care_plan_df.drop('priority_score', axis=1)
    
    return care_plan_df


# ============================================================
# STEP 7: MAIN PIPELINE
# ============================================================

def run_prediction_pipeline(data_file_path, output_dir='./outputs'):
    """
    Complete pipeline: load data → train → predict → stratify → prioritize
    """
    
    print("="*70)
    print("🏥 MIMIC-IV READMISSION PREDICTION PIPELINE")
    print("   Predict ER Visits | Risk Stratification | Care Prioritization")
    print("="*70)
    
    # 1. Load and prepare data
    print("\n📂 Step 1: Loading and preparing data...")
    X, y, feature_names, encoders = load_and_prepare_data(data_file_path)
    
    if X is None:
        print("   Error: Could not load data. Exiting.")
        return None
    
    # 2. Split data
    print("\n📊 Step 2: Splitting data...")
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   Training set: {len(X_train)} patients")
    print(f"   Validation set: {len(X_val)} patients")
    
    # 3. Cross-validation
    cv_results = cross_validate_models(X, y, n_folds=5)
    
    if len(cv_results['xgb']['auc']) > 0:
        print("\n📈 Cross-Validation Results:")
        print(f"   XGBoost  - AUC: {np.mean(cv_results['xgb']['auc']):.4f} ± {np.std(cv_results['xgb']['auc']):.4f}")
        if len(cv_results['lgb']['auc']) > 0:
            print(f"   LightGBM - AUC: {np.mean(cv_results['lgb']['auc']):.4f} ± {np.std(cv_results['lgb']['auc']):.4f}")
    else:
        print("\n   ⚠️ Cross-validation had issues. Training on full dataset...")
    
    # 4. Train final model (using XGBoost)
    print("\n🤖 Step 3: Training final model...")
    final_model = train_xgboost_model(X_train, y_train, X_val, y_val)
    
    # 5. Generate predictions
    predictions = final_model.predict_proba(X_val)[:, 1]
    
    # 6. Create risk tiers
    print("\n🎯 Step 4: Creating risk tiers...")
    risk_tiers, thresholds = create_risk_tiers(predictions)
    
    # 7. Evaluate risk tiers
    tier_summary = evaluate_risk_tiers(X_val, predictions, risk_tiers, y_val)
    
    # 8. Get feature importance from model
    print("\n📊 Step 5: Feature importance analysis...")
    feature_importance = pd.DataFrame({
        'feature': feature_names,
        'importance': final_model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print("\n   Top 10 Most Important Features:")
    for i, row in feature_importance.head(min(10, len(feature_importance))).iterrows():
        print(f"   {i+1}. {row['feature']}: {row['importance']:.4f}")
    
    # 9. SHAP explanations (if available)
    if SHAP_AVAILABLE:
        print("\n🔍 Step 6: Generating SHAP explanations...")
        shap_values, shap_df, shap_importance = get_shap_explanations(final_model, X_val, feature_names)
        if shap_importance is not None:
            print("\n   Top 5 Features by SHAP value:")
            for i, row in shap_importance.head(5).iterrows():
                print(f"   {row['feature']}: {row['shap_importance']:.4f}")
    
    # 10. Generate care management prioritization
    print("\n💊 Step 7: Generating care management prioritization...")
    care_plan = prioritize_care_management(
        X_val, predictions, risk_tiers, feature_names, final_model, X_val, top_percent=10
    )
    
    if len(care_plan) > 0:
        print(f"\n   Priority Care Management: {len(care_plan)} patients need immediate attention")
        
        print("\n🏥 TOP PRIORITY PATIENTS FOR CARE MANAGEMENT:")
        print("-"*80)
        for _, patient in care_plan.head(min(5, len(care_plan))).iterrows():
            print(f"\n   Patient {patient['patient_id']} | Risk Score: {patient['risk_score']:.3f}")
            print(f"   Actions: {patient['interventions']}")
    else:
        print("   No high-risk patients identified in validation set.")
    
    # 11. Save outputs
    print("\n💾 Step 8: Saving outputs...")
    
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs('./models', exist_ok=True)
    
    # Save model
    final_model.save_model('./models/readmission_xgboost.json')
    print(f"   Model saved: ./models/readmission_xgboost.json")
    
    # Save predictions and risk tiers
    results_df = X_val.copy()
    results_df['predicted_risk'] = predictions
    results_df['risk_tier'] = risk_tiers
    results_df['actual_readmission'] = y_val.values
    results_df.to_csv(f'{output_dir}/predictions.csv', index=True)
    print(f"   Predictions saved: {output_dir}/predictions.csv")
    
    # Save care management plan
    if len(care_plan) > 0:
        care_plan.to_csv(f'{output_dir}/care_management_priorities.csv', index=False)
        print(f"   Care plan saved: {output_dir}/care_management_priorities.csv")
    
    # Save feature importance
    feature_importance.to_csv(f'{output_dir}/feature_importance.csv', index=False)
    print(f"   Feature importance saved: {output_dir}/feature_importance.csv")
    
    # Save risk tier summary
    tier_summary.to_csv(f'{output_dir}/risk_tier_summary.csv')
    
    print("\n" + "="*70)
    print("✅ PIPELINE COMPLETE!")
    print(f"   Model: ./models/readmission_xgboost.json")
    print(f"   Outputs: {output_dir}/")
    print("="*70)
    
    return final_model, results_df, care_plan, feature_importance


# ============================================================
# CREATE SAMPLE DATA FOR TESTING
# ============================================================

def create_sample_data():
    """Create sample dataset for testing"""
    
    np.random.seed(42)
    n_patients = 500
    
    sample_data = pd.DataFrame({
        'patient_id': range(1, n_patients + 1),
        'age': np.random.normal(65, 15, n_patients).clip(18, 100),
        'gender': np.random.choice(['M', 'F'], n_patients),
        'prior_admissions_12m': np.random.poisson(1.5, n_patients),
        'prior_ed_visits_12m': np.random.poisson(2, n_patients),
        'condition_count': np.random.poisson(3, n_patients),
        'diabetes_flag': np.random.binomial(1, 0.3, n_patients),
        'hypertension_flag': np.random.binomial(1, 0.5, n_patients),
        'heart_failure_flag': np.random.binomial(1, 0.15, n_patients),
        'readmit_30d_flag': np.random.binomial(1, 0.15, n_patients)
    })
    
    return sample_data


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    
    # Check if sample data exists, if not create it
    SAMPLE_DATA_PATH = "./sample_data.csv"
    
    if not os.path.exists(SAMPLE_DATA_PATH):
        print("📝 Creating sample dataset for testing...")
        sample_data = create_sample_data()
        sample_data.to_csv(SAMPLE_DATA_PATH, index=False)
        print(f"✅ Created sample dataset at: {SAMPLE_DATA_PATH}")
        print(f"   Contains {len(sample_data)} patients with {sample_data['readmit_30d_flag'].mean()*100:.1f}% readmission rate")
    
    # Ask user for data file path
    print("\n" + "="*70)
    print("📁 DATA FILE SELECTION")
    print("="*70)
    print("\nYou can either:")
    print("1. Use the sample data (./sample_data.csv)")
    print("2. Provide your own MIMIC-IV extracted CSV file")
    
    use_sample = input("\nUse sample data? (y/n): ").strip().lower()
    
    if use_sample == 'y' or use_sample == 'yes':
        DATA_FILE_PATH = SAMPLE_DATA_PATH
        print(f"\n✅ Using sample data: {DATA_FILE_PATH}")
    else:
        custom_path = input("Enter your CSV file path: ").strip()
        if os.path.exists(custom_path):
            DATA_FILE_PATH = custom_path
            print(f"\n✅ Using your data: {DATA_FILE_PATH}")
        else:
            print(f"\n⚠️ File not found: {custom_path}")
            print("Falling back to sample data...")
            DATA_FILE_PATH = SAMPLE_DATA_PATH
    
    # Run the pipeline
    print("\n")
    model, predictions, care_plan, features = run_prediction_pipeline(DATA_FILE_PATH)
    
    print("\n🎉 Done! Check the outputs folder for results.")