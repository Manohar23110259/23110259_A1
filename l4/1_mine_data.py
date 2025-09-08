import os
import subprocess
import csv
from pydriller import Repository


REPOS_TO_ANALYZE = [
    "https://github.com/agenda-tech-brasil/agenda-tech-brasil",
    "https://github.com/ag2ai/faststream",
    "https://github.com/567-labs/instructor"
]
CSV_OUTPUT_FILE = "diff_analysis.csv"
COMMITS_LIMIT = None 

def get_histogram_diff(repo_path, parent_sha, commit_sha, file_path):
    if not file_path:
        return ""
    command = [
        'git', 'diff', '--histogram', '--ignore-all-space', '--ignore-blank-lines',
        parent_sha, commit_sha, '--', file_path
    ]
    try:
        result = subprocess.run(
            command, cwd=repo_path, capture_output=True, text=True, check=False
        )
        return result.stdout if result.returncode == 0 else ""
    except Exception as e:
        print(f"  [Error] Could not get histogram diff for {file_path}: {e}")
        return ""

def mine_repositories():
    if not os.path.exists("repos"):
        os.makedirs("repos")

    csv_header = [
        "repo_name", "old_file_path", "new_file_path", "commit_SHA",
        "parent_commit_SHA", "commit_message", "diff_myers", "diff_hist"
    ]
    with open(CSV_OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(csv_header)

    for repo_url in REPOS_TO_ANALYZE:
        repo_name = repo_url.split('/')[-1]
        local_repo_path = os.path.join("repos", repo_name)

        if not os.path.exists(local_repo_path):
            print(f"Cloning {repo_name}...")
            subprocess.run(['git', 'clone', repo_url, local_repo_path], check=True)
        else:
            print(f"{repo_name} already exists. Skipping clone.")

        print(f"Analyzing repository: {repo_name}...")
        
        commits_processed = 0
        with open(CSV_OUTPUT_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            
            for commit in Repository(local_repo_path).traverse_commits():
                if COMMITS_LIMIT is not None and commits_processed >= COMMITS_LIMIT:
                    print(f"  [INFO] Reached commit limit of {COMMITS_LIMIT} for {repo_name}.")
                    break
                
                if not commit.parents:
                    continue

                parent_sha = commit.parents[0]
                print(f"  -> Processing commit {commit.hash[:7]} ({commits_processed + 1})...")

                for mod in commit.modified_files:
                    diff_myers = mod.diff or ""
                    file_path = mod.new_path or mod.old_path
                    diff_hist = get_histogram_diff(local_repo_path, parent_sha, commit.hash, file_path)
                    
                    writer.writerow([
                        repo_name, mod.old_path, mod.new_path,
                        commit.hash, parent_sha, commit.msg,
                        diff_myers, diff_hist
                    ])
                
                commits_processed += 1

if __name__ == "__main__":
    mine_repositories()
    print(f"\n[SUCCESS] Data mining complete! Results saved to {CSV_OUTPUT_FILE}.")

