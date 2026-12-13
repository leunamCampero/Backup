"""Step 4c: GA vs MLCC on Grenoble 2026 with cost A (200/415/590/750 EUR/m by initial LTS), the cost of the paper.

For four budgets the GA (30 plans x 30 generations, as in steps 4 and 4b) is run twice: started from random plans,
and started with the MLCC plan in its first generation. Writes results/ga_vs_mlcc/cost_A/{summary,ga_history}.csv.
"""
import sys, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pandas as pd
from cyclelts import config
from cyclelts.optimization import ga_vs_mlcc_costs

BUDGETS = [5e6, 10e6, 20e6, 26.5e6]   # 26.5 M EUR = half the budget that completes the network (53.1 M EUR)

if __name__ == "__main__":
    out = config.GA_VS_MLCC_DIR / "cost_A"
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(b, s) for b in BUDGETS for s in (False, True)]
    t = time.time()
    with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
        res = list(ex.map(ga_vs_mlcc_costs, *zip(*jobs)))
    pd.DataFrame([r[0] for r in res]).to_csv(out / "summary.csv", index=False)
    pd.concat([r[1] for r in res], ignore_index=True).to_csv(out / "ga_history.csv", index=False)
    print(f"{len(jobs)} runs in {(time.time() - t) / 60:.0f} min ->", out)
