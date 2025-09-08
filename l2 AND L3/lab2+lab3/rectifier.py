import argparse, pandas as pd, re

def is_specific(text):
    return text and len([t for t in re.findall(r'\w+', text) if len(t) > 3]) > 0

def rectify_row(row):
    if is_specific(row['llm_message']):
        return row['llm_message']
    if row['filename'] in str(row['commit_message']):
        return row['commit_message']
    return f"{row['change_type'].lower()}: {row['filename']}"

def main(in_csv, out_csv):
    df = pd.read_csv(in_csv)
    df['rectified_message'] = df.apply(rectify_row, axis=1)
    df.to_csv(out_csv, index=False)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--in_csv', required=True)
    parser.add_argument('--out_csv', default='./results/files_rectified.csv')
    args = parser.parse_args()
    main(args.in_csv, args.out_csv)

