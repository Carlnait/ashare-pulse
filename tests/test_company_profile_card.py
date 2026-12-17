"""Offline unit tests for Plan-A lightweight company profile cards."""

from __future__ import annotations

import pandas as pd

from data_provider.fundamental_adapter import AkshareFundamentalAdapter
from src.analyzer import AnalysisResult, GeminiAnalyzer
from src.services.email_card_renderer import render_email_card_html
from src.services.report_viewmodel import MetricVM, build_dashboard_viewmodel, build_stock_viewmodel


def test_fundamental_adapter_company_profile_helpers_and_fallback():
    assert AkshareFundamentalAdapter._extract_region_label("浙江省杭州市滨江区网商路1号") == "浙江杭州"
    assert AkshareFundamentalAdapter._extract_region_label("北京市朝阳区建国门外大街") == "北京"
    assert AkshareFundamentalAdapter._extract_listing_year("2010-08-18") == "2010年"

    adapter = AkshareFundamentalAdapter()

    def _fake_candidates(candidates, **_kwargs):
        func_name = candidates[0][0]
        if func_name == "stock_profile_cninfo":
            return (
                pd.DataFrame([{
                    "所属行业": "电网设备",
                    "注册地址": "江苏省南京市江宁经济技术开发区",
                    "上市日期": "2003-10-16",
                    "主营业务": "",
                }]),
                "stock_profile_cninfo",
                [],
            )
        if func_name == "stock_zyjs_ths":
            return (
                pd.DataFrame([{
                    "主营业务": "电网自动化及工业控制产品研发与销售",
                }]),
                "stock_zyjs_ths",
                [],
            )
        return None, None, []

    adapter._call_df_candidates = _fake_candidates  # type: ignore[method-assign]
    profile = adapter.get_company_profile("600406")
    assert profile["industry"] == "电网设备"
    assert profile["region"] == "江苏南京"
    assert profile["listing_year"] == "2003年"
    assert "电网自动化" in profile["main_business"]


def test_analyzer_company_profile_enrichment_and_snapshot():
    analyzer = GeminiAnalyzer.__new__(GeminiAnalyzer)
    context = {
        "date": "2026-12-17",
        "today": {"close": 24.5, "open": 24.0, "high": 24.8, "low": 23.9, "pct_chg": 2.08, "volume": 100000, "amount": 245000000},
        "yesterday": {"close": 24.0},
        "realtime": {
            "price": 24.5,
            "volume_ratio": 1.35,
            "turnover_rate": 2.1,
            "total_mv": 196_500_000_000.0,
            "circ_mv": 180_200_000_000.0,
            "source": "tencent",
        },
        "fundamental_context": {
            "company_profile": {
                "industry": "电网设备",
                "region": "江苏南京",
                "listing_year": "2003年",
            }
        },
    }
    snapshot = analyzer._build_market_snapshot(context)
    assert snapshot["total_mv"] == "1965.0亿"
    assert snapshot["circ_mv"] == "1802.0亿"

    result = AnalysisResult(
        code="600406",
        name="国电南瑞",
        sentiment_score=76,
        trend_prediction="看多",
        operation_advice="买入",
        decision_type="buy",
        report_language="zh",
        market_snapshot=snapshot,
        dashboard={
            "core_conclusion": {"one_sentence": "特高压高景气延续，回踩支撑关注。"},
            "company_profile": {
                "main_business": "专注电网自动化、继电保护及特高压柔性输电装备研发制造。",
                "concepts": ["特高压", "智能电网", "电网设备", "特高压"],
                "company_type": "央企",
            },
        },
    )
    analyzer._enrich_company_profile(result, context)
    cp = result.dashboard["company_profile"]
    assert cp["industry"] == "电网设备"
    assert cp["region"] == "江苏南京"
    assert cp["listing_year"] == "2003年"
    assert cp["company_type"] == "央企"
    assert cp["total_mv"] == "1965.0亿"
    assert cp["circ_mv"] == "1802.0亿"
    assert cp["concepts"] == ["特高压", "智能电网", "电网设备"]


def test_viewmodel_and_email_card_render_company_profile():
    result = AnalysisResult(
        code="600406",
        name="国电南瑞",
        sentiment_score=78,
        trend_prediction="看多",
        operation_advice="买入",
        decision_type="buy",
        current_price=24.5,
        change_pct=2.08,
        report_language="zh",
        market_snapshot={"total_mv": "1965.0亿", "circ_mv": "1802.0亿"},
        dashboard={
            "core_conclusion": {"one_sentence": "趋势向上，可择机分批布局。"},
            "company_profile": {
                "main_business": "聚焦电网自动化与特高压输变电核心设备，是国家电网核心技术支撑平台。",
                "industry": "电网设备",
                "concepts": ["电网设备", "特高压", "智能电网", "虚拟电厂"],
                "company_type": "央企",
                "region": "江苏南京",
                "listing_year": "2003年",
            },
        },
    )

    vm = build_stock_viewmodel(
        result,
        fundamentals_fn=lambda _r, _l: ([], [], ["特高压", "充电桩"]),
    )
    assert vm.company_profile is not None
    assert vm.company_profile.industry == "电网设备"
    assert vm.company_profile.concepts == ("特高压", "智能电网", "虚拟电厂")
    assert vm.company_profile.total_mv == "1965.0亿"
    assert vm.company_profile.company_type == "央企"

    dash_vm = build_dashboard_viewmodel([result])
    html = render_email_card_html(dash_vm)
    assert html is not None
    assert "公司名片" in html
    assert "电网设备" in html
    assert "央企" in html
    assert "江苏南京" in html
    assert "2003年" in html
    assert "1965.0亿" in html
    assert "聚焦电网自动化与特高压输变电核心设备" in html
    assert "虚拟电厂" in html

    # Verify clean omission when no company profile info exists
    bare_result = AnalysisResult(
        code="000001",
        name="平安银行",
        sentiment_score=55,
        trend_prediction="震荡",
        operation_advice="持有",
        decision_type="hold",
        report_language="zh",
        dashboard={"core_conclusion": {"one_sentence": "区间震荡为主。"}},
    )
    bare_vm = build_dashboard_viewmodel([bare_result])
    bare_html = render_email_card_html(bare_vm)
    assert bare_html is not None
    assert "公司名片" not in bare_html
    assert isinstance(MetricVM("k", "v"), MetricVM)
