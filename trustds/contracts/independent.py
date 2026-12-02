"""Numerical oracles independent of the analytical producer's estimator/test APIs.

These routines use elementary sums/ranks and distribution CDFs. They deliberately
never call sklearn metric functions or scipy's high-level hypothesis tests.
"""

import math
import statistics
import numpy as np
import pandas as pd
from scipy.special import stdtr, stdtrit, chdtrc, fdtrc


def descriptive(values: list[float]) -> dict:
    n = len(values)
    if not n:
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
    mean = statistics.mean(values)
    variance = statistics.variance(values) if n > 1 else None
    ordered = sorted(values)

    def quantile(q):
        k = (n - 1) * q
        i = int(k)
        return ordered[i] + (ordered[min(i + 1, n - 1)] - ordered[i]) * (k - i)

    half = (
        float(stdtrit(n - 1, 0.975)) * math.sqrt(variance / n)
        if n > 1 and variance
        else 0.0
    )
    return dict(
        n=n,
        mean=mean,
        median=statistics.median(values),
        std=math.sqrt(variance) if variance is not None else None,
        variance=variance,
        ci=[mean - half, mean + half],
        total=math.fsum(values),
        q1=quantile(0.25),
        q3=quantile(0.75),
    )


def _auc(y, score):
    yes = np.asarray(y, dtype=bool)
    n1 = int(yes.sum())
    n0 = len(yes) - n1
    if not n1 or not n0:
        raise ValueError("ROC-AUC requires positive and negative examples")
    ranks = pd.Series(score).rank(method="average").to_numpy()
    return float((ranks[yes].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def evaluation(prediction: dict, task_type: str) -> dict:
    y = np.asarray(prediction["actual"])
    predicted = np.asarray(prediction["predicted"])
    if len(y) != len(predicted) or not len(y):
        raise ValueError("Invalid prediction length")
    if task_type == "regression":
        errors = y.astype(float) - predicted.astype(float)
        mse = math.fsum(float(x * x) for x in errors) / len(errors)
        denominator = math.fsum(
            (float(v) - statistics.mean(map(float, y))) ** 2 for v in y
        )
        numerator = mse * len(y)
        return dict(
            mae=statistics.mean(map(abs, errors)),
            mse=mse,
            rmse=math.sqrt(mse),
            r2=(
                1 - numerator / denominator
                if denominator
                else (1.0 if numerator == 0 else 0.0)
            ),
        )
    labels = prediction.get("classes", sorted(set(y) | set(predicted)))
    if not set(y) <= set(labels) or not set(predicted) <= set(labels):
        raise ValueError("Unknown prediction class")
    matrix = [
        [
            sum(a == left and b == right for a, b in zip(y, predicted))
            for right in labels
        ]
        for left in labels
    ]
    precision = recall = f1 = 0.0
    for i in range(len(labels)):
        true = matrix[i][i]
        support = sum(matrix[i])
        output = sum(row[i] for row in matrix)
        prec = true / output if output else 0.0
        rec = true / support if support else 0.0
        precision += support * prec
        recall += support * rec
        f1 += support * (2 * prec * rec / (prec + rec) if prec + rec else 0.0)
    result = dict(
        accuracy=sum(matrix[i][i] for i in range(len(labels))) / len(y),
        precision=precision / len(y),
        recall=recall / len(y),
        f1=f1 / len(y),
        confusion_matrix=matrix,
    )
    if "probabilities" in prediction:
        probs = np.asarray(prediction["probabilities"], dtype=float)
        if (
            probs.shape != (len(y), len(labels))
            or not np.isfinite(probs).all()
            or (probs < 0).any()
            or (probs > 1).any()
            or not np.allclose(probs.sum(axis=1), 1)
        ):
            raise ValueError("Invalid class probabilities")
        if len(set(y)) == len(labels):
            aucs = [_auc(y == label, probs[:, i]) for i, label in enumerate(labels)]
            result["roc_auc"] = aucs[1] if len(labels) == 2 else statistics.mean(aucs)
    return result


def hypothesis(frame, method: str, columns: list[str]) -> dict:
    """Recompute test statistic, tail probability, sample sizes, df and effect."""
    dof = None
    effect = None
    if method == "chi_square":
        pairs = frame[columns[:2]].dropna()
        left = sorted(pairs.iloc[:, 0].unique(), key=str)
        right = sorted(pairs.iloc[:, 1].unique(), key=str)
        table = np.array(
            [
                [sum((pairs.iloc[:, 0] == a) & (pairs.iloc[:, 1] == b)) for b in right]
                for a in left
            ],
            dtype=float,
        )
        n = int(table.sum())
        expected = np.outer(table.sum(axis=1), table.sum(axis=0)) / n
        dof = (len(left) - 1) * (len(right) - 1)
        difference = np.abs(table - expected)
        if dof == 1:
            difference = np.maximum(difference - 0.5, 0)
        statistic = float(np.sum(difference**2 / expected))
        p = float(chdtrc(dof, statistic))
        effect = math.sqrt(statistic / (n * min(len(left) - 1, len(right) - 1)))
    else:
        paired = method in ("pearson", "spearman", "paired_t")
        data = frame[columns].dropna() if paired else frame
        groups = [list(map(float, data[c].dropna())) for c in columns]
        a, b = groups[:2]
        na, nb = len(a), len(b)
        n = list(map(len, groups))
        if method in ("pearson", "spearman"):
            if method == "spearman":
                a = pd.Series(a).rank().tolist()
                b = pd.Series(b).rank().tolist()
            ma, mb = statistics.mean(a), statistics.mean(b)
            numerator = math.fsum((x - ma) * (y - mb) for x, y in zip(a, b))
            denominator = math.sqrt(
                math.fsum((x - ma) ** 2 for x in a)
                * math.fsum((y - mb) ** 2 for y in b)
            )
            statistic = max(-1.0, min(1.0, numerator / denominator))
            effect = statistic
            dof = na - 2
            p = (
                0.0
                if abs(statistic) == 1
                else float(
                    2
                    * stdtr(
                        na - 2,
                        -abs(statistic) * math.sqrt((na - 2) / (1 - statistic**2)),
                    )
                )
            )
        elif method == "independent_t":
            va, vb = statistics.variance(a), statistics.variance(b)
            diff = statistics.mean(a) - statistics.mean(b)
            variance = va / na + vb / nb
            statistic = diff / math.sqrt(variance)
            dof = variance**2 / ((va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1))
            p = float(2 * stdtr(dof, -abs(statistic)))
            effect = diff / math.sqrt((va + vb) / 2)
        elif method == "paired_t":
            diffs = [x - y for x, y in zip(a, b)]
            sd = statistics.stdev(diffs)
            statistic = statistics.mean(diffs) / (sd / math.sqrt(na))
            dof = na - 1
            p = float(2 * stdtr(dof, -abs(statistic)))
            effect = statistics.mean(diffs) / sd
        elif method == "mannwhitney":
            combined = a + b
            ranks = pd.Series(combined).rank().to_numpy()
            statistic = float(ranks[:na].sum() - na * (na + 1) / 2)
            counts = pd.Series(combined).value_counts().to_numpy()
            total = na + nb
            variance = (
                na
                * nb
                / 12
                * ((total + 1) - sum(t**3 - t for t in counts) / (total * (total - 1)))
            )
            z = (abs(statistic - na * nb / 2) - 0.5) / math.sqrt(variance)
            p = min(1.0, math.erfc(z / math.sqrt(2)))
            effect = 2 * statistic / (na * nb) - 1
        elif method == "anova":
            total = sum(n)
            grand = math.fsum(math.fsum(g) for g in groups) / total
            between = math.fsum(
                len(g) * (statistics.mean(g) - grand) ** 2 for g in groups
            )
            within = math.fsum(
                math.fsum((x - statistics.mean(g)) ** 2 for x in g) for g in groups
            )
            statistic = (between / (len(groups) - 1)) / (within / (total - len(groups)))
            p = float(fdtrc(len(groups) - 1, total - len(groups), statistic))
            dof = [len(groups) - 1, total - len(groups)]
            effect = between / (between + within)
        elif method == "kruskal":
            combined = [v for g in groups for v in g]
            ranks = pd.Series(combined).rank().to_numpy()
            total = len(combined)
            offset = 0
            sums = []
            for g in groups:
                sums.append(float(ranks[offset : offset + len(g)].sum()))
                offset += len(g)
            counts = pd.Series(combined).value_counts().to_numpy()
            correction = 1 - sum(t**3 - t for t in counts) / (total**3 - total)
            statistic = (
                12
                / (total * (total + 1))
                * sum(s * s / size for s, size in zip(sums, n))
                - 3 * (total + 1)
            ) / correction
            p = float(chdtrc(len(groups) - 1, statistic))
            dof = len(groups) - 1
            effect = max(0, (statistic - len(groups) + 1) / (total - len(groups)))
        else:
            raise ValueError("Unsupported independent test")
    return dict(
        statistic=statistic,
        p_value=p,
        sample_sizes=n,
        degrees_of_freedom=dof,
        effect_size=effect,
    )


def equivalent(left, right) -> bool:
    if left is None or right is None:
        return left is right
    if isinstance(left, (list, tuple)):
        return (
            isinstance(right, (list, tuple))
            and len(left) == len(right)
            and all(equivalent(a, b) for a, b in zip(left, right))
        )
    if isinstance(left, (float, int, np.number)) and isinstance(
        right, (float, int, np.number)
    ):
        return (
            math.isfinite(float(left))
            and math.isfinite(float(right))
            and math.isclose(float(left), float(right), rel_tol=1e-7, abs_tol=1e-8)
        )
    return left == right
