"""Explicitly selected tests; observational evidence never implies causation."""

import numpy as np
from scipy import stats
from statsmodels.stats.multitest import multipletests


def describe(values):
    a = np.asarray([x for x in values if x is not None], dtype=float)
    if not len(a):
        return dict(
            n=0,
            mean=None,
            median=None,
            std=None,
            variance=None,
            ci=None,
            total=0.0,
            q1=None,
            q3=None,
        )
    ci = (
        stats.t.interval(0.95, len(a) - 1, loc=a.mean(), scale=stats.sem(a))
        if len(a) > 1 and a.std() > 0
        else (a.mean(), a.mean())
    )
    return dict(
        n=len(a),
        mean=float(a.mean()),
        median=float(np.median(a)),
        std=float(a.std(ddof=1)) if len(a) > 1 else None,
        variance=float(a.var(ddof=1)) if len(a) > 1 else None,
        ci=list(map(float, ci)),
        total=float(a.sum()),
        q1=float(np.quantile(a, 0.25)),
        q3=float(np.quantile(a, 0.75)),
    )


def hypothesis(df, method, columns):
    if any(c not in df for c in columns):
        raise ValueError("Unknown statistical column")
    notes = [
        "Association does not establish causation.",
        "Sampling independence must be established by the study design.",
    ]
    if method == "chi_square":
        import pandas as pd

        table = pd.crosstab(df[columns[0]], df[columns[1]])
        if min(table.shape) < 2:
            raise ValueError("Chi-square requires at least two categories per variable")
        statistic, p, dof, expected = stats.chi2_contingency(table)
        notes.append(
            f"Minimum expected cell count: {expected.min():.3f}; values below 5 weaken the approximation."
        )
        effect = np.sqrt(
            statistic / (table.to_numpy().sum() * min(np.array(table.shape) - 1))
        )
        n = int(table.to_numpy().sum())
    else:
        paired = method in ("pearson", "spearman", "paired_t")
        groups = (
            [df[columns].dropna()[c].to_numpy(dtype=float) for c in columns]
            if paired
            else [df[c].dropna().to_numpy(dtype=float) for c in columns]
        )
        if min(map(len, groups)) < 3:
            raise ValueError("Each sample requires at least three observations")
        if any(np.ptp(g) == 0 for g in groups):
            raise ValueError("Constant samples are unsupported for this test")
        a, b = groups[:2]
        dof = None
        effect = None
        if method in ("pearson", "spearman"):
            result = getattr(stats, method + "r")(a, b)
            effect = float(result.statistic)
            dof = len(a) - 2
        elif method == "independent_t":
            result = stats.ttest_ind(a, b, equal_var=False)
            dof = float(result.df)
            effect = float(
                (a.mean() - b.mean()) / np.sqrt((a.var(ddof=1) + b.var(ddof=1)) / 2)
            )
            notes.append(
                "Welch test; normality and independent samples required for small samples."
            )
        elif method == "paired_t":
            result = stats.ttest_rel(a, b)
            dof = len(a) - 1
            effect = (
                float((a - b).mean() / (a - b).std(ddof=1)) if (a - b).std() else None
            )
            notes.append("Rows must represent meaningful matched pairs.")
        elif method == "mannwhitney":
            result = stats.mannwhitneyu(
                a, b, alternative="two-sided", method="asymptotic", use_continuity=True
            )
            effect = float(2 * result.statistic / (len(a) * len(b)) - 1)
        elif method == "anova":
            result = stats.f_oneway(*groups)
            dof = [len(groups) - 1, sum(map(len, groups)) - len(groups)]
            grand = np.concatenate(groups).mean()
            between = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
            within = sum(np.sum((g - g.mean()) ** 2) for g in groups)
            effect = float(between / (between + within))
            notes.append(
                "ANOVA assumes normal residuals and equal variances; use Kruskal when inappropriate."
            )
        elif method == "kruskal":
            result = stats.kruskal(*groups)
            dof = len(groups) - 1
            effect = float(
                max(
                    0,
                    (result.statistic - len(groups) + 1)
                    / (sum(map(len, groups)) - len(groups)),
                )
            )
        else:
            raise ValueError("Unsupported test")
        statistic, p = float(result.statistic), float(result.pvalue)
        n = [len(g) for g in groups]
        notes.append(
            "Normality Shapiro p-values (first 500 observations): "
            + str([float(stats.shapiro(g[:500]).pvalue) for g in groups])
        )
    if not np.isfinite(statistic) or not np.isfinite(p):
        raise ValueError("Undefined statistical result")
    return dict(
        method=method,
        columns=columns,
        statistic=float(statistic),
        p_value=float(p),
        sample_sizes=n,
        degrees_of_freedom=dof,
        effect_size=effect,
        limitations=notes,
    )


def adjust_pvalues(values):
    return multipletests(values, method="holm")[1].tolist()
