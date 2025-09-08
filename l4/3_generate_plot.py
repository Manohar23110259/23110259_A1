import matplotlib.pyplot as plt
import re

STATS_FILE = "mismatch_statistics.txt"
PLOT_OUTPUT_FILE = "mismatches_plot.png"

def create_plot():
    stats = {}
    try:
        with open(STATS_FILE, 'r') as f:
            for line in f:
                if line.startswith("#Mismatches"):
                    match = re.search(r"#Mismatches for (.*) files: (\d+)", line)
                    if match:
                        category = match.group(1)
                        count = int(match.group(2))
                        stats[category] = count
    except FileNotFoundError:
        print(f"[ERROR] '{STATS_FILE}' not found. Please run '2_analyze_data.py' first.")
        return
        
    categories = list(stats.keys())
    counts = list(stats.values())

    plt.figure(figsize=(10, 6))
    bars = plt.bar(categories, counts, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])
    plt.title('Discrepancies Between Myers and Histogram Diff Algorithms')
    plt.ylabel('Number of Mismatches')
    plt.xlabel('File Category')
    
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2.0, yval, int(yval), va='bottom')

    plt.tight_layout()
    plt.savefig(PLOT_OUTPUT_FILE)

if __name__ == "__main__":
    create_plot()
    print(f"[SUCCESS] Plot has been generated and saved as '{PLOT_OUTPUT_FILE}'.")


