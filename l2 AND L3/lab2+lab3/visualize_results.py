import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

def plot_classification_results(in_csv, out_plot_file):
    df = pd.read_csv(in_csv)

    semantic_counts = df['semantic_class'].value_counts()
    token_counts = df['token_class'].value_counts()

    labels = ['Major', 'Minor']
    semantic_values = [semantic_counts.get('Major', 0), semantic_counts.get('Minor', 0)]
    token_values = [token_counts.get('Major', 0), token_counts.get('Minor', 0)]

    x = np.arange(len(labels))
    width = 0.35

    fig, ax = plt.subplots(figsize=(10, 7))
    rects1 = ax.bar(x - width/2, semantic_values, width, label='Semantic (CodeBERT)')
    rects2 = ax.bar(x + width/2, token_values, width, label='Token (BLEU)')

    ax.set_ylabel('Number of Fixes')
    ax.set_title('Bug-Fix Classification: Major vs. Minor')
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend()

    ax.bar_label(rects1, padding=3)
    ax.bar_label(rects2, padding=3)

    fig.tight_layout()
    
    plt.savefig(out_plot_file)
    print(f"\nPlot generated and saved to '{out_plot_file}'")

if __name__ == "__main__":
    input_file = "./results/final_analysis.csv"
    output_file = "./results/classification_comparison.png"
    plot_classification_results(input_file, output_file)

