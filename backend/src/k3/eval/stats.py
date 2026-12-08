"""Margins of error for accuracy figures."""

import math
import random
from collections.abc import Sequence

Z_95 = 1.959964


def wilson_interval(correct: int, total: int, z: float = Z_95) -> tuple[float, float]:
    """95% Wilson score interval for a proportion.

    Better than the plain "p ± 1.96·SE" for small n and for rates near 0% or 100%,
    which is exactly our situation (20 test invoices, accuracy close to 100%).
    """
    if total == 0:
        return (0.0, 1.0)
    p = correct / total
    denom = 1 + z**2 / total
    centre = (p + z**2 / (2 * total)) / denom
    half = z * math.sqrt(p * (1 - p) / total + z**2 / (4 * total**2)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def bootstrap_interval(
    per_document: Sequence[tuple[int, int]],
    resamples: int = 2000,
    seed: int = 0,
) -> tuple[float, float]:
    """95% interval for overall field accuracy, resampling whole invoices.

    Fields on the same invoice fail together (one blurry scan breaks several fields),
    so they are not independent. Resampling invoices, not fields, keeps that in.
    `per_document` holds (correct fields, scored fields) per invoice.
    """
    docs = [d for d in per_document if d[1] > 0]
    if not docs:
        return (0.0, 1.0)
    rng = random.Random(seed)  # noqa: S311 - statistics, not security
    rates = []
    for _ in range(resamples):
        sample = rng.choices(docs, k=len(docs))
        rates.append(sum(c for c, _ in sample) / sum(t for _, t in sample))
    rates.sort()
    return (rates[int(0.025 * resamples)], rates[int(0.975 * resamples) - 1])
