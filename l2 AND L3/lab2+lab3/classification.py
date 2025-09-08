import pandas as pd
import numpy as np

def classify_and_check_agreement(in_csv, out_csv):
    df = pd.read_csv(in_csv)

    SEMANTIC_THRESHOLD = 0.80
    TOKEN_THRESHOLD = 0.75

    df['semantic_class'] = np.where(df['semantic_similarity'] >= SEMANTIC_THRESHOLD, 'Minor', 'Major')
    df['token_class'] = np.where(df['token_similarity'] >= TOKEN_THRESHOLD, 'Minor', 'Major')

    df['classes_agree'] = np.where(df['semantic_class'] == df['token_class'], 'YES', 'NO')
    
    df.to_csv(out_csv, index=False)
    print(f"Classification complete. Final dataset saved to '{out_csv}'")
    
    print("\n--- Classification Summary ---")
    print("\nSemantic Classification:")
    print(df['semantic_class'].value_counts())
    
    print("\nToken Classification:")
    print(df['token_class'].value_counts())
    
    print("\nAgreement between classifications:")
    print(df['classes_agree'].value_counts())

if __name__ == "__main__":
    input_file = "./results/similarity.csv"
    output_file = "./results/final_analysis.csv"
    classify_and_check_agreement(input_file, output_file)

