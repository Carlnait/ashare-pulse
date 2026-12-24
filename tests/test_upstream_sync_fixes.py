"""Offline unit tests for upstream bugfixes synced into ashare-pulse."""

from __future__ import annotations

from unittest.mock import patch

import pandas as pd

from data_provider.base import is_kc_cy_stock
from data_provider.tushare_fetcher import TushareFetcher
from src.agent.events import _read_quote_float
from src.agent.tools.analysis_tools import _handle_calculate_ma, _handle_get_volume_analysis
from src.llm.gemini_transport import build_gemini_payload
from src.llm.generation_params import is_anthropic_claude_5_plus, is_minimax_m4_model
from src.utils.rsi import wilder_rsi


def test_star_cdr_689_routing_and_price_limit():
    assert is_kc_cy_stock("689009") is True
    assert is_kc_cy_stock("688001") is True
    assert is_kc_cy_stock("600519") is False
    fetcher = TushareFetcher.__new__(TushareFetcher)
    assert fetcher._convert_stock_code("689009") == "689009.SH"
    assert fetcher._convert_stock_code("605001") == "605001.SH"


def test_wilder_rsi_steady_on_flat_bars():
    closes = pd.Series([10.0, 10.5, 11.0, 10.8, 11.2, 11.5, 11.3, 11.6, 11.6, 11.6])
    rsi = wilder_rsi(closes, period=6, fill_warmup=False)
    assert rsi.iloc[-1] == rsi.iloc[-2] == rsi.iloc[-3]


def test_quote_float_rejects_bool_and_non_finite():
    assert _read_quote_float({"price": True}, "price") is None
    assert _read_quote_float({"price": float("nan")}, "price") is None
    assert _read_quote_float({"price": float("inf")}, "price") is None
    assert _read_quote_float({"price": "12.34%"}, "price") == 12.34


def test_llm_late_2026_model_handling():
    assert is_anthropic_claude_5_plus("claude-sonnet-5-5") is True
    assert is_minimax_m4_model("MiniMax-M4-Highspeed") is True

    p_g35 = build_gemini_payload(
        wire_model="gemini-3.5-flash-lite",
        messages=[{"role": "user", "content": "hi"}],
        reasoning_effort="none",
    )
    assert p_g35["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "MINIMAL"}

    p_g38 = build_gemini_payload(
        wire_model="gemini-3.8-flash",
        messages=[{"role": "user", "content": "hi"}],
        reasoning_effort="minimal",
    )
    assert p_g38["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "LOW"}

    p_g4c = build_gemini_payload(
        wire_model="gemini-4-carbon",
        messages=[{"role": "user", "content": "hi"}],
        reasoning_effort="xhigh",
    )
    assert p_g4c["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "HIGH"}


def test_analysis_tools_ma_and_volume_edge_cases():
    short_df = pd.DataFrame({
        "close": [10.0, 10.2, 10.2, 10.5, 10.5, 10.8],
        "volume": [1000, 1200, 900, 1500, 800, 2000],
    })
    with patch("src.services.history_loader.load_history_df", return_value=(short_df, "Mock")):
        ma_res = _handle_calculate_ma("600519", periods="0,20,60")
        assert "ma0" not in ma_res["ma"]
        assert ma_res["ma_alignment"] == "数据不足"

        vol_res = _handle_get_volume_analysis("600519", days=6)
        assert vol_res["avg_down_day_volume"] == 0
        assert vol_res["avg_up_day_volume"] > 0
