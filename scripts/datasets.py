from pathlib import Path
import numpy as np
import pandas as pd


def retail(seed=42, n=120):
    rng = np.random.default_rng(seed)
    q = rng.integers(1, 10, n).astype(float)
    price = np.round(rng.uniform(3, 70, n), 2)
    df = pd.DataFrame(
        {
            "quantity": q,
            "unit_price": price,
            "customer_id": rng.integers(1, 30, n),
            "region": rng.choice(["North", "South", "East", "West"], n),
            "month": np.arange(n) // 10 + 1,
            "sales": q * price + rng.normal(0, 5, n),
            "loyal": np.where(q > 5, "yes", "no"),
        }
    )
    df.loc[7, "quantity"] = np.nan
    return df


if __name__ == "__main__":
    p = Path("datasets/sample")
    p.mkdir(parents=True, exist_ok=True)
    retail().to_csv(p / "retail.csv", index=False)
