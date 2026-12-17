"""선택 · 18일 실제 Open-Meteo JSON을 가져옵니다. 인터넷 호출/가상 응답 없음."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import argparse
import json
import pandas as pd
from common.config import output, write_json, save_csv, sha256, logical_path
from common.plotting import plt, save_figure


def convert(source):
    raw = json.loads(source.read_text(encoding="utf-8-sig"))
    h = raw["hourly"]
    keys = ["time", "temperature_2m", "precipitation"]
    if len({len(h[k]) for k in keys}) != 1 or not h["time"]:
        raise ValueError("배열 길이 불일치 또는 빈 예보")
    units = raw["hourly_units"]
    if not all(k in units for k in keys) or not raw.get("timezone"):
        raise ValueError("시간대 또는 단위 정보 없음")
    df = pd.DataFrame({k: h[k] for k in keys})
    df["time"] = pd.to_datetime(df["time"], errors="raise")
    if df.time.duplicated().any():
        raise ValueError("예보 시각 중복")
    df["timezone"] = raw["timezone"]
    df["temperature_2m"] = pd.to_numeric(df["temperature_2m"], errors="raise")
    df["precipitation"] = pd.to_numeric(df["precipitation"], errors="raise")
    return df.sort_values("time"), units


def main():
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    args = p.parse_args()
    df, units = convert(args.source)
    out = output(5) / "weather"
    save_csv(df, out / "weather_hourly.csv")
    daily = (
        df.assign(date=df.time.dt.date)
        .groupby("date")["temperature_2m"]
        .agg(["mean", "min", "max", "count"])
        .reset_index()
    )
    save_csv(daily, out / "weather_daily.csv")
    write_json(
        out / "weather_source.json",
        {
            "source": logical_path(args.source),
            "sha256": sha256(args.source),
            "timezone": df.timezone.iloc[0],
            "units": units,
            "kind": "forecast_not_observation",
            "rows": len(df),
        },
    )
    fig, ax = plt.subplots(figsize=(9, 3.6))
    ax.plot(df.time, df.temperature_2m, label="Forecast")
    ax.set(
        title="Open-Meteo hourly forecast",
        xlabel=df.timezone.iloc[0],
        ylabel=f"Temperature ({units['temperature_2m']})",
    )
    ax.legend()
    fig.autofmt_xdate()
    save_figure(fig, out / "figures/weather_temperature.png")
    print(daily)


if __name__ == "__main__":
    main()
