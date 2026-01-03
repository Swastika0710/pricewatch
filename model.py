# model.py
from dataclasses import dataclass
import numpy as np
import pandas as pd
from prophet import Prophet

@dataclass
class DealResult:
    status: str
    expected: float | None = None
    lower: float | None = None
    upper: float | None = None
    deal_pct: float | None = None
    score_0_100: float | None = None
    label: str | None = None
    needed_points: int | None = None

def history_to_prophet_df(rows) -> pd.DataFrame:
    # rows: iterable with keys ts_utc, price
    df = pd.DataFrame([{"ds": r["ts_utc"], "y": r["price"]} for r in rows])
    if df.empty:
        return df
    df["ds"] = pd.to_datetime(df["ds"], utc=True).dt.tz_convert(None)
    df["y"] = df["y"].astype(float)
    return df

def score_deal(history_df: pd.DataFrame, today_price: float) -> DealResult:
    if len(history_df) < 14:
        return DealResult(status="cold_start", needed_points=14)

    m = Prophet(
        weekly_seasonality=True,
        daily_seasonality=False,
        yearly_seasonality=False,
        interval_width=0.90
    )
    m.fit(history_df)

    # score "now" using the last timestamp in the history (daily collection works well)
    future = pd.DataFrame({"ds": [history_df["ds"].iloc[-1]]})
    pred = m.predict(future).iloc[0]

    expected = float(pred["yhat"])
    lower = float(pred["yhat_lower"])
    upper = float(pred["yhat_upper"])

    deal_pct = (expected - today_price) / max(expected, 1e-9)
    score = float(np.clip(50 + 200 * deal_pct, 0, 100))

    if today_price < lower:
        label = "good_deal"
    elif today_price > upper:
        label = "overpriced"
    else:
        label = "normal"

    return DealResult(
        status="ok",
        expected=expected, lower=lower, upper=upper,
        deal_pct=float(deal_pct),
        score_0_100=score,
        label=label
    )
