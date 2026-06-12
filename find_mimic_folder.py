# find_mimic_folder.py
# Run this to find where your MIMIC files are

import os

print("="*60)
print("🔍 MIMIC-IV FOLDER LOCATOR")
print("="*60)

# Common places to look
search_paths = [
    r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop\RS",
    r"C:\Users\Shubham.Athare\Desktop\RS",
    r"C:\Users\Shubham.Athare\OneDrive - R Systems International Ltd\Desktop",
    r"C:\Users\Shubham.Athare\Desktop",
]

print("\n🔍 Searching for 'admissions.csv' file...")
print("(This might take a minute)\n")

found_files = []

for search_path in search_paths:
    if not os.path.exists(search_path):
        continue
    
    print(f"Searching in: {search_path}")
    
    # Walk through directories
    for root, dirs, files in os.walk(search_path):
        if 'admissions.csv' in files:
            full_path = os.path.join(root, 'admissions.csv')
            found_files.append(root)
            print(f"  ✅ FOUND at: {root}")
            break
    
    if found_files:
        break

if found_files:
    hosp_path = found_files[0]
    print("\n" + "="*60)
    print("✅ YOUR HOSP FOLDER IS:")
    print(f"   {hosp_path}")
    print("="*60)
    
    # Check if icu folder is in same parent
    parent = os.path.dirname(hosp_path)
    icu_path = os.path.join(parent, 'icu')
    if os.path.exists(icu_path):
        print(f"✅ ICU folder found at: {icu_path}")
    else:
        print(f"⚠️ ICU folder not found at: {icu_path}")
    
    print("\n📝 Please copy and paste this path when asked:")
    print(f"   {hosp_path}")
    
else:
    print("\n❌ Could not find admissions.csv")
    print("\nPlease manually check where your files are located.")
    print("Your files should be in a folder containing:")
    print("  - admissions.csv")
    print("  - patients.csv")
    print("  - diagnoses_icd.csv")
    print("  - etc.")
    
    print("\nCommon locations to check:")
    for path in search_paths:
        if os.path.exists(path):
            print(f"  - {path}")
            # List subfolders
            try:
                for item in os.listdir(path):
                    item_path = os.path.join(path, item)
                    if os.path.isdir(item_path):
                        print(f"      📁 {item}")
            except:
                pass