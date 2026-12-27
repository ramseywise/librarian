"""The model price table, the spend cap built on it, and the startup refusal of unknown models."""

from __future__ import annotations

import pytest

from librarian.api.security import ChatLimiter
from librarian.api.startup import find_model_problems
from librarian.config import Settings
from librarian.pricing import DEFAULT_CHAT_MODEL, PRICES, TokenUsage, cost_usd, price_for


def test_default_model_is_in_the_table() -> None:
    assert DEFAULT_CHAT_MODEL == "claude-sonnet-5-5"
    assert price_for(DEFAULT_CHAT_MODEL) is not None


def test_every_price_is_positive_and_cache_read_is_cheaper_than_input() -> None:
    for model, p in PRICES.items():
        assert 0 < p.cache_read < p.input < p.output, model
        assert p.cache_write >= p.input, model


def test_cost_counts_each_token_class_at_its_own_rate() -> None:
    # Sonnet 5.5: $2 in, $10 out, $0.10 cache read, $2.50 cache write per MTok.
    usage = TokenUsage(
        input=1_000_000, output=1_000_000, cache_read=1_000_000, cache_write=1_000_000
    )
    assert cost_usd("claude-sonnet-5-5", usage) == pytest.approx(2 + 10 + 0.10 + 2.50)


def test_cost_of_an_unknown_model_raises() -> None:
    with pytest.raises(KeyError):
        cost_usd("claude-nope", TokenUsage(input=1))


def test_dated_snapshot_ids_price_as_their_alias() -> None:
    assert price_for("claude-haiku-4-5-20251001") == price_for("claude-haiku-4-5")
    assert price_for("claude-nope-20251001") is None


def test_token_usage_adds() -> None:
    assert TokenUsage(1, 2, 3, 4) + TokenUsage(10, 20, 30, 40) == TokenUsage(11, 22, 33, 44)


def test_limiter_prices_cache_reads_below_input() -> None:
    s = Settings(_env_file=None, anthropic_model="claude-sonnet-5-5")
    limiter = ChatLimiter()
    limiter.record_usage(s, TokenUsage(cache_read=1_000_000))
    assert limiter.spent_usd() == pytest.approx(0.10)
    limiter.record_usage(s, TokenUsage(input=1_000_000))
    assert limiter.spent_usd() == pytest.approx(2.10)


def test_limiter_errs_high_for_an_unknown_model() -> None:
    s = Settings(_env_file=None, anthropic_model="claude-nope")
    limiter = ChatLimiter()
    limiter.record_usage(s, TokenUsage(output=1_000_000))
    assert limiter.spent_usd() == pytest.approx(max(p.output for p in PRICES.values()))


def test_startup_refuses_an_unknown_model_and_names_the_known_ones() -> None:
    (error,) = find_model_problems(Settings(_env_file=None, anthropic_model="claude-nope"))
    assert "claude-nope" in error and "claude-sonnet-5-5" in error


def test_startup_accepts_a_known_model() -> None:
    assert find_model_problems(Settings(_env_file=None, anthropic_model="claude-haiku-4-5")) == []


def test_pricing_check_passes_when_fresh_and_fails_when_stale(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from datetime import date, timedelta

    from librarian import pricing

    monkeypatch.setenv("ANTHROPIC_MODEL", DEFAULT_CHAT_MODEL)
    monkeypatch.setattr(
        pricing, "PRICES_REVIEWED", date.today() - timedelta(days=pricing.MAX_AGE_DAYS)
    )
    assert pricing.main(["check"]) == 0
    assert "last reviewed" in capsys.readouterr().out
    monkeypatch.setattr(
        pricing, "PRICES_REVIEWED", date.today() - timedelta(days=pricing.MAX_AGE_DAYS + 1)
    )
    assert pricing.main(["check"]) == 1
    assert "FAIL" in capsys.readouterr().err


def test_pricing_check_fails_for_a_model_missing_from_the_table(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from librarian import pricing
    from librarian.config import get_settings

    monkeypatch.setenv("ANTHROPIC_MODEL", "claude-nope")
    get_settings.cache_clear()
    try:
        assert pricing.main(["check"]) == 1
    finally:
        monkeypatch.undo()
        get_settings.cache_clear()


def test_pricing_check_passes_while_the_review_is_fresh(monkeypatch: pytest.MonkeyPatch) -> None:
    import librarian.pricing as pricing

    monkeypatch.setattr(pricing, "review_age_days", lambda today=None: 0)
    assert pricing.main(["check"]) == 0


def test_pricing_check_fails_once_the_review_is_stale(monkeypatch: pytest.MonkeyPatch) -> None:
    import librarian.pricing as pricing

    monkeypatch.setattr(pricing, "review_age_days", lambda today=None: pricing.MAX_AGE_DAYS + 1)
    assert pricing.main(["check"]) == 1


def test_cartographer_costs_sessions_from_the_one_price_table() -> None:
    from librarian.tools.cartographer import enrich

    # No second table: the module's cost comes from librarian.pricing.
    assert not hasattr(enrich, "_MODEL_PRICING")
    # Opus 4.7 is $5 / $25 / $0.50 read / $6.25 write; the old cartographer table said $15 / $75.
    m = 1_000_000
    assert enrich._compute_cost(m, m, m, m, "claude-opus-4-7") == pytest.approx(5 + 25 + 6.25 + 0.5)
    assert enrich._compute_cost(m, 0, 0, 0, "claude-haiku-4-5-20251001") == pytest.approx(1.0)


def test_cartographer_prices_unknown_ids_by_longest_prefix_then_fallback() -> None:
    from librarian.tools.cartographer import enrich

    assert enrich._pricing_model("claude-opus-5-5[1m]") == "claude-opus-5-5"
    assert enrich._pricing_model("") == "claude-sonnet-4-6"
    assert enrich._pricing_model("some-other-model") == "claude-sonnet-4-6"
