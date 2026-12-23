"""Shared standard-library helpers for the analytics projects."""

from __future__ import annotations

import csv
import html
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "daily_projects" / "data"
VISUALS_DIR = ROOT / "dashbords" / "visualizations"
COLORS = ["#2563eb", "#0f766e", "#d97706", "#7c3aed", "#db2777"]
DATA_COLUMNS = [
    "project", "record_type", "record_id", "date", "category", "segment",
    "metric_1", "value_1", "metric_2", "value_2", "metric_3", "value_3",
    "metric_4", "value_4", "status", "details",
]
DATA_FILES = {
    "commercial_analytics.csv",
    "markets_risk_forecasts.csv",
    "people_health.csv",
    "50_day_analytics.csv",
    "commerce_customer.csv",
    "operations_supply_chain.csv",
    "sustainability_environment.csv",
    "workforce_education.csv",
    "technology_data.csv",
    "public_services_health.csv",
    "finance_risk.csv",
    "social_policy.csv",
}


def make_record(
    record_id: str,
    *,
    date: str = "",
    category: str = "",
    segment: str = "",
    metrics: Iterable[tuple[str, Any]] = (),
    status: str = "",
    details: str = "",
) -> dict[str, Any]:
    metric_pairs = list(metrics)
    if len(metric_pairs) > 4:
        raise ValueError("A consolidated CSV record supports at most four metric/value pairs.")
    record: dict[str, Any] = {
        "record_id": record_id,
        "date": date,
        "category": category,
        "segment": segment,
        "status": status,
        "details": details,
    }
    for index, (name, value) in enumerate(metric_pairs, start=1):
        record[f"metric_{index}"] = name
        record[f"value_{index}"] = value
    return record


def save_project_data(
    filename: str,
    project: str,
    record_type: str,
    records: Iterable[dict[str, Any]],
    *,
    output_dir: Path = DATA_DIR,
) -> Path:
    if filename not in DATA_FILES:
        raise ValueError(f"Unsupported consolidated data file: {filename}")

    path = output_dir / filename
    output_dir.mkdir(parents=True, exist_ok=True)
    existing: list[dict[str, str]] = []
    if path.exists():
        with path.open(newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames != DATA_COLUMNS:
                raise ValueError(f"Unexpected columns in consolidated file: {path}")
            existing = [
                row for row in reader
                if row["project"] != project or row["record_type"] != record_type
            ]

    new_records = []
    for record in records:
        unknown = set(record) - set(DATA_COLUMNS[2:])
        if unknown:
            raise ValueError(f"Unexpected record fields: {', '.join(sorted(unknown))}")
        new_records.append({
            "project": project,
            "record_type": record_type,
            **{column: record.get(column, "") for column in DATA_COLUMNS[2:]},
        })

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=DATA_COLUMNS)
        writer.writeheader()
        writer.writerows(existing)
        writer.writerows(new_records)
    return path


def _text(x: float, y: float, value: Any, *, size: int = 12,
          color: str = "#526174", weight: int = 400, anchor: str = "start") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(value))}</text>'
    )


def _number(value: float) -> str:
    magnitude = abs(value)
    if magnitude >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if magnitude >= 10_000:
        return f"{value / 1_000:.0f}k"
    if magnitude >= 1_000:
        return f"{value / 1_000:.1f}k"
    if magnitude < 1 and value != 0:
        return f"{value:.1%}"
    return f"{value:,.0f}" if value.is_integer() else f"{value:,.1f}"


def _panel(panel: dict[str, Any], x: int, y: int, width: int, height: int) -> str:
    left, top, right, bottom = x + 54, y + 66, x + width - 24, y + height - 42
    plot_width, plot_height = right - left, bottom - top
    parts = [
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="14" '
        'fill="#ffffff" stroke="#e4eaf1"/>',
        _text(x + 24, y + 36, panel["title"], size=16, color="#172b4d", weight=700),
    ]

    if panel["type"] == "scatter":
        points = panel["points"]
        xs = [point[0] for point in points]
        ys = [point[1] for point in points]
        xmin, xmax = min(xs), max(xs)
        ymin, ymax = min(ys), max(ys)
        dx, dy = xmax - xmin or 1, ymax - ymin or 1
        parts.append(_text(left, y + 56, panel.get("x_label", ""), size=10))
        parts.append(_text(right, bottom + 27, panel.get("y_label", ""), size=10, anchor="end"))
        for i in range(5):
            gy = top + plot_height * i / 4
            parts.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{right}" y2="{gy:.1f}" stroke="#edf1f5"/>')
        for px, py in points:
            cx = left + (px - xmin) / dx * plot_width
            cy = bottom - (py - ymin) / dy * plot_height
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.3" fill="{COLORS[0]}" fill-opacity=".52"/>')
    else:
        if panel["type"] == "line":
            series = panel["series"]
            all_values = [value for item in series for value in item["values"]]
            labels = series[0]["labels"]
        else:
            labels = panel["labels"]
            all_values = panel["values"]
        low, high = min(all_values), max(all_values)
        if panel["type"] == "bar":
            high = max(high * 1.12, 1) if high >= 0 else 0
            low = min(low * 1.12, 0)
        else:
            span = high - low
            padding = span * 0.12 if span else max(abs(high) * 0.12, 1)
            low, high = low - padding, high + padding

        for i in range(5):
            gy = top + plot_height * i / 4
            tick = high - (high - low) * i / 4
            parts.append(f'<line x1="{left}" y1="{gy:.1f}" x2="{right}" y2="{gy:.1f}" stroke="#edf1f5"/>')
            parts.append(_text(left - 9, gy + 4, _number(tick), size=10, anchor="end"))

        if panel["type"] == "line":
            denominator = max(len(labels) - 1, 1)
            for index, item in enumerate(series):
                points = []
                for i, value in enumerate(item["values"]):
                    px = left + i / denominator * plot_width
                    py = bottom - (value - low) / (high - low) * plot_height
                    points.append(f"{px:.1f},{py:.1f}")
                color = COLORS[index % len(COLORS)]
                parts.append(
                    f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" '
                    'stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
                )
                parts.append(
                    f'<circle cx="{right - 92 + index * 94}" cy="{y + 55}" r="4" fill="{color}"/>'
                )
                parts.append(_text(right - 82 + index * 94, y + 59, item["name"], size=10))
        else:
            count = len(panel["values"])
            slot = plot_width / count
            bar_width = min(44, slot * 0.58)
            zero_y = bottom - (0 - low) / (high - low) * plot_height
            for i, value in enumerate(panel["values"]):
                px = left + slot * i + (slot - bar_width) / 2
                py = bottom - (value - low) / (high - low) * plot_height
                bar_y = min(py, zero_y)
                bar_height = abs(zero_y - py)
                parts.append(
                    f'<rect x="{px:.1f}" y="{bar_y:.1f}" width="{bar_width:.1f}" '
                    f'height="{bar_height:.1f}" rx="4" fill="{COLORS[0]}"/>'
                )
                label_y = bar_y + 17 if value >= 0 else bar_y + bar_height - 5
                parts.append(_text(px + bar_width / 2, label_y,
                                   _number(value), size=10, color="#ffffff",
                                   weight=700, anchor="middle"))

        for index in sorted({0, len(labels) // 2, len(labels) - 1}):
            lx = left + index / max(len(labels) - 1, 1) * plot_width
            parts.append(_text(lx, bottom + 23, labels[index], size=10, anchor="middle"))
    return "\n".join(parts)


def save_dashboard(
    *,
    filename: str,
    title: str,
    subtitle: str,
    kpis: list[tuple[str, str, str]],
    panels: list[dict[str, Any]],
    output_dir: Path = VISUALS_DIR,
) -> Path:
    """Write a self-contained, image-ready four-panel SVG dashboard."""
    if len(kpis) != 4 or len(panels) != 4:
        raise ValueError("A dashboard requires exactly four KPI cards and four chart panels.")

    width, height = 1440, 1000
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">',
        "<title id=\"title\">" + html.escape(title) + "</title>",
        "<desc id=\"description\">" + html.escape(subtitle) + "</desc>",
        '<rect width="100%" height="100%" fill="#f3f6fa"/>',
        _text(48, 62, title, size=28, color="#12233f", weight=750),
        _text(48, 91, subtitle, size=13),
    ]

    card_y, card_height, gutter = 118, 102, 16
    card_width = (width - 96 - 3 * gutter) / 4
    for index, (label, value, note) in enumerate(kpis):
        x = 48 + index * (card_width + gutter)
        parts.extend([
            f'<rect x="{x:.1f}" y="{card_y}" width="{card_width:.1f}" height="{card_height}" '
            'rx="14" fill="#ffffff" stroke="#e4eaf1"/>',
            _text(x + 18, card_y + 27, label, size=11, weight=600),
            _text(x + 18, card_y + 62, value, size=25, color="#172b4d", weight=750),
            _text(x + 18, card_y + 84, note, size=10),
        ])

    panel_width, panel_height = 660, 315
    for index, panel in enumerate(panels):
        x = 48 + (index % 2) * (panel_width + 24)
        y = 246 + (index // 2) * (panel_height + 18)
        parts.append(_panel(panel, x, y, panel_width, panel_height))

    parts.extend([
        _text(48, 928, "DEMO DATA  •  Illustrative analysis only; not operational, financial, clinical, or personnel advice.",
              size=11, color="#64748b"),
        _text(width - 48, 928, "ANALYTICS PROJECTS  /  PYTHON", size=10, color="#64748b", anchor="end"),
        "</svg>",
    ])
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    path.write_text("\n".join(parts), encoding="utf-8")
    return path


def line_panel(title: str, labels: list[str], values: list[float],
               name: str = "Series") -> dict[str, Any]:
    return {"type": "line", "title": title, "series": [
        {"name": name, "labels": labels, "values": values},
    ]}


def bar_panel(title: str, labels: list[str], values: list[float]) -> dict[str, Any]:
    return {"type": "bar", "title": title, "labels": labels, "values": values}


def scatter_panel(title: str, points: list[tuple[float, float]],
                  x_label: str, y_label: str) -> dict[str, Any]:
    return {"type": "scatter", "title": title, "points": points,
            "x_label": x_label, "y_label": y_label}
