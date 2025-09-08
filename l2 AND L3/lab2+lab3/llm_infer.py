import argparse
import pandas as pd
from transformers import pipeline
from tqdm import tqdm

def prompt_for_file(row):
    # Safely handle NaN or non-string diffs
    diff = str(row['diff']) if pd.notna(row['diff']) else ""
    diff = diff[:400]  
    return (
        f"File: {row['filename']}\n"
        f"Change: {row['change_type']}\n"
        f"Diff:\n{diff}\n\n"
        f"Write a concise commit subject."
    )

def main(files_csv, out_csv, model="mamiksik/CommitPredictorT5"):
    df = pd.read_csv(files_csv)
    generator = pipeline("text2text-generation", model=model, device=-1)

    messages = []
    for _, row in tqdm(df.iterrows(), total=len(df), desc="Generating commit messages"):
        try:
            prompt = prompt_for_file(row)
            output = generator(prompt, max_new_tokens=64, truncation=True)
            messages.append(output[0]['generated_text'])
        except Exception as e:
            messages.append(f"[ERROR: {str(e)}]")

    df['llm_message'] = messages
    df.to_csv(out_csv, index=False, encoding="utf-8")
    print(f"\n LLM inference completed. Results saved in {out_csv}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--files_csv', required=True)
    parser.add_argument('--out_csv', default='./results/files_with_llm.csv')
    args = parser.parse_args()
    main(args.files_csv, args.out_csv)

