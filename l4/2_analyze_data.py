import pandas as pd
import os

INPUT_CSV = "diff_analysis.csv"
FINAL_CSV_OUTPUT = "final_dataset.csv"
OUTPUT_STATS_FILE = "mismatch_statistics.txt"

def categorize_file(filepath):
    if not isinstance(filepath, str):
        return "Other"
    filename = os.path.basename(filepath.lower())
    if 'readme' in filename:
        return "README"
    if 'license' in filename:
        return "LICENSE"
    if 'test' in filepath.lower() or 'tests' in filepath.lower():
        return "Test Code"
    if any(filepath.lower().endswith(ext) for ext in ['.java', '.cpp', '.h', '.py', '.js', '.go', '.xml', '.md']):
         return "Source Code"
    return "Other"

def analyze_data():
    print("Reading the generated CSV file...")
    try:
        df = pd.read_csv(INPUT_CSV)
    except FileNotFoundError:
        print(f"[ERROR] '{INPUT_CSV}' not found. Please run '1_mine_data.py' first.")
        return

    df['diff_myers'] = df['diff_myers'].fillna('')
    df['diff_hist'] = df['diff_hist'].fillna('')

    print("Comparing diffs and categorizing files...")
    df['Discrepancy'] = df.apply(lambda row: 'Yes' if row['diff_myers'].strip() != row['diff_hist'].strip() else 'No', axis=1)
    
    df['file_category'] = df['new_file_path'].fillna(df['old_file_path']).apply(categorize_file)
    
    print(f"Saving the final dataset with discrepancies to '{FINAL_CSV_OUTPUT}'...")
    df.to_csv(FINAL_CSV_OUTPUT, index=False)

    mismatch_counts = df[df['Discrepancy'] == 'Yes']['file_category'].value_counts()
    
    final_counts = {
        "Source Code": mismatch_counts.get("Source Code", 0),
        "Test Code": mismatch_counts.get("Test Code", 0),
        "README": mismatch_counts.get("README", 0),
        "LICENSE": mismatch_counts.get("LICENSE", 0)
    }

    with open(OUTPUT_STATS_FILE, 'w') as f:
        print("\n--- Mismatch Statistics ---")
        f.write("--- Mismatch Statistics ---\n")
        
        total_mismatches = sum(final_counts.values())
        print(f"Total Discrepancies Found: {total_mismatches}")
        f.write(f"Total Discrepancies Found: {total_mismatches}\n\n")

        for category, count in final_counts.items():
            line = f"#Mismatches for {category} files: {count}"
            print(line)
            f.write(line + "\n")

if __name__ == "__main__":
    analyze_data()
    print(f"\n[SUCCESS] Analysis complete! Final dataset saved to '{FINAL_CSV_OUTPUT}'.")
    print(f"Statistics saved to '{OUTPUT_STATS_FILE}'.")
