import argparse, pandas as pd
from sentence_transformers import SentenceTransformer, util

def main(in_csv, out_csv):
    df = pd.read_csv(in_csv)
    model = SentenceTransformer("all-MiniLM-L6-v2")
    sims = {}
    for col in ['commit_message','llm_message','rectified_message']:
        sims[col] = util.cos_sim(
            model.encode(df['diff'].astype(str).tolist(), convert_to_tensor=True),
            model.encode(df[col].astype(str).tolist(), convert_to_tensor=True)
        ).diagonal().cpu().numpy()
        df['sim_'+col] = sims[col]
    df.to_csv(out_csv, index=False)
    print("RQ1 Developer Precise:", (df['sim_commit_message']>0.65).mean()*100)
    print("RQ2 LLM Precise:", (df['sim_llm_message']>0.65).mean()*100)
    print("RQ3 Rectifier Precise:", (df['sim_rectified_message']>0.65).mean()*100)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--in_csv', required=True)
    parser.add_argument('--out_csv', default='./results/eval.csv')
    args = parser.parse_args()
    main(args.in_csv, args.out_csv)

