import pandas as pd

def baseline_stats(in_csv, out_summary, out_ext):
    df = pd.read_csv(in_csv)

    total_commits = df['hash'].nunique() if 'hash' in df.columns else df['commit_hash'].nunique()
    total_files = len(df)
    avg_files_per_commit = total_files / total_commits
    common_ext = df['filename'].dropna().apply(lambda x: x.split('.')[-1]).value_counts()

    fix_col = None
    for candidate in ["llm_inference", "llm_message", "fix_type"]:
        if candidate in df.columns:
            fix_col = candidate
            break

    if fix_col:
        fix_types = df[fix_col].value_counts()
        fix_types.to_csv("./results/fix_type_distribution.csv", header=["Count"])
        print(f"Fix type distribution saved using column: {fix_col}")
    else:
        print("No fix type column found in CSV, skipping fix type distribution.")

    summary = {
        "Total_Commits": [total_commits],
        "Total_Files": [total_files],
        "Avg_Files_Per_Commit": [avg_files_per_commit]
    }
    pd.DataFrame(summary).to_csv(out_summary, index=False)
    common_ext.to_csv(out_ext, header=["Count"])

    print("Baseline statistics saved.")

if __name__ == "__main__":
    baseline_stats("./results/files_rectified.csv",
                   "./results/baseline_summary.csv",
                   "./results/extension_distribution.csv")

