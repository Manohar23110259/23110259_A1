import pandas as pd
from radon.complexity import cc_visit
from radon.metrics import mi_visit
from radon.raw import analyze

def compute_metrics(code):

    try:
        cc = sum(block.complexity for block in cc_visit(code))
        mi = mi_visit(code, True)
        loc = analyze(code).loc
        return mi, cc, loc
    except Exception:
        return None, None, None

def structural_metrics(in_csv, out_csv):

    df = pd.read_csv(in_csv)
    results = []
    
    for _, row in df.iterrows():
        mi_b, cc_b, loc_b = compute_metrics(str(row.get('source_before', '')))
        mi_a, cc_a, loc_a = compute_metrics(str(row.get('source_current', '')))
        
        results.append({
            "hash": row.get('hash', ''),
            "filename": row.get('filename', ''),
            "MI_Change": (mi_a or 0) - (mi_b or 0),
            "CC_Change": (cc_a or 0) - (cc_b or 0),
            "LOC_Change": (loc_a or 0) - (loc_b or 0),
        })
  
    pd.DataFrame(results).to_csv(out_csv, index=False)
    print(f"Structural metrics analysis completed. Results saved to {out_csv}")

if __name__ == "__main__":
    structural_metrics("./results/files_rectified.csv", "./results/structural_metrics.csv")

