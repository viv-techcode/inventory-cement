"""Regression checks for temporal features, uncertainty and order arithmetic."""
from datetime import date
from statistics import NormalDist

import numpy as np
import pandas as pd
import pytest

from inventory_app.forecasting import _select_best_model, feature_row, prepare_series, training_matrix
from inventory_app.risk import calculate_inventory_risk


def test_future_targets_cannot_change_past_training_features():
    values = np.arange(80, dtype=float) + 10
    dates = pd.date_range("2024-04-01", periods=80, freq="W-MON")
    before, _ = training_matrix(values, dates)
    changed = values.copy()
    changed[60:] = 999999
    after, _ = training_matrix(changed, dates)
    np.testing.assert_array_equal(before[:57], after[:57])
    np.testing.assert_array_equal(feature_row(values[:60], target_date=dates[60])[:4], values[56:60][::-1])


def test_incomplete_final_week_is_excluded():
    dates = list(pd.date_range("2024-04-07", periods=80, freq="W-SUN"))
    dates.append(dates[-1] + pd.Timedelta(days=3))
    history = pd.DataFrame(dict(date=dates, consumption_qty=[10.0]*80+[999999.0],
                                project_site_id="Site", material="Cement", unit="bag"))
    series = prepare_series(history, "Site", "Cement", "weekly")
    assert len(series.values) == 80
    assert series.values[-1] == 10


def test_model_selection_uses_validation_wape_and_keeps_simple_baseline_near_ties():
    rows = [
        {"model": "Naive", "status": "available", "selection_mae": 12, "selection_wape_pct": 30},
        {"model": "Moving Average", "status": "available", "selection_mae": 10, "selection_wape_pct": 30},
        {"model": "XGBoost", "status": "available", "selection_mae": 8, "selection_wape_pct": 29},
    ]
    model, reason = _select_best_model(rows)
    assert model == "Moving Average"
    assert "5% validation WAPE improvement hurdle" in reason

    rows[-1]["selection_wape_pct"] = 27
    model, reason = _select_best_model(rows)
    assert model == "XGBoost"
    assert reason is None


def test_service_level_and_lead_variability_drive_minmax_order():
    result = calculate_inventory_risk(on_hand_stock=20, forecast_weekly_demand=70,
        forecast_error_sigma=0, daily_demand_std=3, lead_time_days=7, lead_time_std_days=2,
        order_cost_inr=500, unit_price_inr=100, pack_size=10, service_level=.95,
        incoming_qty=10, as_of=date(2026, 7, 2))
    safety = NormalDist().inv_cdf(.95) * np.sqrt(7*3**2 + 10**2*2**2)
    assert result["safety_stock"] == pytest.approx(safety)
    assert result["reorder_point"] == pytest.approx(70+safety)
    assert result["order_quantity"] == np.ceil((140+safety-20-10)/10)*10
    assert result["suggestion"]["quantity"] == result["order_quantity"]


def test_covered_pipeline_does_not_trigger_minimum_order():
    result = calculate_inventory_risk(on_hand_stock=0, forecast_weekly_demand=70,
        forecast_error_sigma=0, daily_demand_std=0, lead_time_days=7,
        order_cost_inr=500, unit_price_inr=100, incoming_qty=1000,
        minimum_order_qty=500, pack_size=10)
    assert result["order_quantity"] == 0
