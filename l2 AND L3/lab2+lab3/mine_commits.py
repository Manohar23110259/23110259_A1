import re
import os
import argparse
import pandas as pd
import csv
from pydriller import Repository

# Keywords that indicate bug-fixing commits
BUGFIX_KEYWORDS = r'\b(fix|fixes|fixed|bug|bugfix|patch|hotfix|issue|repair)\b'

def is_bugfix(msg):
    """Check if a commit message indicates a bug fix"""
    return msg and re.search(BUGFIX_KEYWORDS, msg, re.I)

def run(repo_path, outdir):
    os.makedirs(outdir, exist_ok=True)
    commits_list, files_list = [], []

    for commit in Repository(path_to_repo=repo_path).traverse_commits():
        if not is_bugfix(commit.msg):
            continue

        commits_list.append({
            'hash': commit.hash,
            'message': commit.msg,
            'author': commit.author.name if commit.author else None,
            'author_date': commit.author_date.isoformat() if commit.author_date else None,
            'parents': ';'.join(commit.parents) if commit.parents else "",
            'is_merge': commit.merge,
        })

        for mod in commit.modified_files:
            files_list.append({
                'commit_hash': commit.hash,
                'commit_message': commit.msg,
                'filename': mod.new_path or mod.old_path or mod.filename,
                'change_type': mod.change_type.name if mod.change_type else None,
                'source_before': (mod.source_code_before or ""),
                'source_after': (mod.source_code or ""),
                'diff': (mod.diff or ""),
            })

    pd.DataFrame(commits_list).to_csv(
        os.path.join(outdir, 'commits.csv'),
        index=False, encoding="utf-8",
        quoting=csv.QUOTE_ALL, escapechar="\\"
    )
    pd.DataFrame(files_list).to_csv(
        os.path.join(outdir, 'files.csv'),
        index=False, encoding="utf-8",
        quoting=csv.QUOTE_ALL, escapechar="\\"
    )

    print("Mining finished. Results saved in", outdir)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', required=True, help="Path to local repo")
    parser.add_argument('--outdir', default='./results', help="Output directory")
    args = parser.parse_args()
    run(args.repo, args.outdir)

