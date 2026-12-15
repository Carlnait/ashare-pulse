"""Offline unit tests for scripts/update_stock_list.py."""

from __future__ import annotations

import json
from unittest.mock import patch

import scripts.update_stock_list as picker


def test_normalize_and_filter_candidates():
    assert picker._normalize_code("sh600519") == "600519"
    assert picker._normalize_code("SZ.000001") == "000001"

    # Excluded names: ST, *ST, delisting, N/C new listings
    assert picker._is_excluded_name("ST测试")
    assert picker._is_excluded_name("*ST风险")
    assert picker._is_excluded_name("退市某股")
    assert picker._is_excluded_name("N新股")
    assert picker._is_excluded_name("C创业新")
    assert not picker._is_excluded_name("正常股份")

    # Price, code prefix, and min_amount filters
    assert picker._build_candidate("600000", "浦发银行", 10.5, 5.2, 30.0, 30_000_000, raw_amount=50_000_000) is not None
    assert picker._build_candidate("600000", "高价股", 35.0, 5.2, 30.0, 30_000_000, raw_amount=50_000_000) is None
    assert picker._build_candidate("600000", "低成交额", 10.5, 5.2, 30.0, 30_000_000, raw_amount=10_000_000) is None
    assert picker._build_candidate("830001", "北交所", 10.5, 5.2, 30.0, 30_000_000, raw_amount=50_000_000) is None
    assert picker._build_candidate("600000", "*ST示例", 10.5, 5.2, 30.0, 30_000_000, raw_amount=50_000_000) is None


def test_select_top_by_industry_dedup_and_unknown():
    candidates = [
        {"code": "600001", "name": "甲", "price": 10.0, "change": 10.0, "industry": "软件"},
        {"code": "600002", "name": "乙", "price": 12.0, "change": 9.0, "industry": "软件"},
        {"code": "000001", "name": "丙", "price": 8.0, "change": 8.0, "industry": "未知"},
        {"code": "000002", "name": "丁", "price": 9.0, "change": 7.0, "industry": "未知"},
        {"code": "300001", "name": "戊", "price": 15.0, "change": 6.0, "industry": "汽车"},
    ]
    selected = picker.select_top_by_industry(candidates, top_n=4)
    codes = [item["code"] for item in selected]
    assert codes == ["600001", "000001", "000002", "300001"]


def test_fetch_candidates_via_sina_api_mocked():
    mock_rows = [
        {"code": "688203", "name": "海正生材", "trade": "20.74", "changepercent": 20.02, "amount": 200_000_000},
        {"code": "300001", "name": "*ST测试", "trade": "5.00", "changepercent": 19.99, "amount": 100_000_000},
        {"code": "600519", "name": "贵州茅台", "trade": "1500.00", "changepercent": 5.0, "amount": 5_000_000_000},
        {"code": "000812", "name": "陕西金叶", "trade": "3.70", "changepercent": 10.12, "amount": 80_000_000},
    ]
    with patch.object(picker, "_curl_get_text", return_value=json.dumps(mock_rows)):
        result = picker.fetch_candidates_via_sina_api(max_price=30.0, min_amount=30_000_000, max_pages=1)
    assert [item["code"] for item in result] == ["688203", "000812"]
