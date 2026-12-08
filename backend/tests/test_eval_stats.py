import pytest

from k3.eval.stats import bootstrap_interval, wilson_interval


def test_wilson_matches_known_value() -> None:
    # 18 of 20 correct: the standard Wilson 95% interval is about 69.9% to 97.2%.
    low, high = wilson_interval(18, 20)
    assert low == pytest.approx(0.699, abs=0.001)
    assert high == pytest.approx(0.972, abs=0.001)


def test_wilson_stays_below_100_percent_when_all_correct() -> None:
    low, high = wilson_interval(20, 20)
    assert high == pytest.approx(1.0)
    assert low < 0.85  # 20 of 20 still leaves real doubt


def test_wilson_with_nothing_scored_is_fully_uncertain() -> None:
    assert wilson_interval(0, 0) == (0.0, 1.0)


def test_bootstrap_is_repeatable_and_contains_the_estimate() -> None:
    docs = [(9, 10), (10, 10), (7, 10), (10, 10), (8, 10)]
    first = bootstrap_interval(docs, resamples=500, seed=1)
    assert first == bootstrap_interval(docs, resamples=500, seed=1)
    assert first[0] <= 44 / 50 <= first[1]


def test_bootstrap_with_identical_documents_has_no_spread() -> None:
    assert bootstrap_interval([(5, 5)] * 4, resamples=100) == (1.0, 1.0)
