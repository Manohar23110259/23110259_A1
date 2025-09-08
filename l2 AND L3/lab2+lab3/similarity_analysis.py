import pandas as pd
from transformers import RobertaTokenizer, RobertaModel
import torch
from sacrebleu.metrics import BLEU
import numpy as np
from tqdm import tqdm

tokenizer = RobertaTokenizer.from_pretrained("microsoft/codebert-base")
model = RobertaModel.from_pretrained("microsoft/codebert-base")

def compute_semantic_similarity(code1, code2):
    if not isinstance(code1, str) or not isinstance(code2, str):
        return 0.0

    inputs1 = tokenizer(code1, return_tensors="pt", max_length=512, truncation=True)
    inputs2 = tokenizer(code2, return_tensors="pt", max_length=512, truncation=True)
    
    with torch.no_grad():
        embedding1 = model(**inputs1).pooler_output
        embedding2 = model(**inputs2).pooler_output

    cos_sim = torch.nn.functional.cosine_similarity(embedding1, embedding2)
    return cos_sim.item()

def compute_bleu_score(code1, code2):
    if not isinstance(code1, str) or not isinstance(code2, str):
        return 0.0
        
    bleu = BLEU()
    score = bleu.corpus_score([code1], [[code2]])
    return score.score

def main(in_csv, out_csv):
    df = pd.read_csv(in_csv)
    
    tqdm.pandas(desc="Calculating Semantic Similarity")
    df['semantic_similarity'] = df.progress_apply(
        lambda row: compute_semantic_similarity(row['source_before'], row['source_after']), axis=1
    )
    
    tqdm.pandas(desc="Calculating BLEU Score (Token Similarity)")
    df['token_similarity'] = df.progress_apply(
        lambda row: compute_bleu_score(row['source_before'], row['source_after']), axis=1
    )

    df.to_csv(out_csv, index=False)
    print(f"\nSimilarity analysis complete. Results saved to '{out_csv}'")

if __name__ == "__main__":
    input_file = "./results/files_rectified.csv"
    output_file = "./results/similarity.csv"
    main(input_file, output_file)
