"""Математичні моделі для MCP-сервера.

Реалізації дублюють backend/app/services/analytics_service.py навмисно:
MCP-сервер розгортається окремо і не залежить від пакетів FastAPI/pydantic-settings.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from math import log, sqrt
from statistics import median
from typing import Any, Dict, List, Sequence

from sqlalchemy.orm import Session

from database import Asset, Category, Department

DAYS_PER_YEAR = 365.25

METHODS = ("linear", "declining", "syd")

DEFAULT_RATES = {
    "Комп'ютерна техніка": 25.0,
    "Офісні меблі": 10.0,
    "Транспорт": 15.0,
    "Побутова техніка": 20.0,
    "Обладнання": 12.5,
    "Інше": 10.0,
}

CONDITION_SCORES = {"NEW": 100.0, "GOOD": 85.0, "SATISFACTORY": 65.0, "POOR": 35.0, "BAD": 10.0}

CRITERIA = [
    ("wear", "Знос", "cost"),
    ("age", "Вік", "cost"),
    ("condition_score", "Стан", "benefit"),
    ("residual_ratio", "Залишкова вартість", "benefit"),
]


def _as_date(value: Any) -> date:
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except (ValueError, TypeError):
        return date.today()


def add_months(start: date, months: int) -> date:
    total = start.year * 12 + (start.month - 1) + months
    year, month0 = divmod(total, 12)
    month = month0 + 1
    return date(year, month, min(start.day, monthrange(year, month)[1]))


def useful_life(annual_rate: float) -> float:
    return max(1.0, 100.0 / max(float(annual_rate or 0.0), 1.0))


def _expenses(cost: float, method: str, rate: float, salvage_rate: float, factor: float):
    life = useful_life(rate)
    salvage = cost * min(max(float(salvage_rate or 0.0), 0.0), 0.95)
    depreciable = max(cost - salvage, 0.0)
    full_years = int(life)
    fraction = life - full_years
    if fraction < 1e-9:
        full_years = max(full_years - 1, 0)
        fraction = 1.0
    periods = full_years + 1

    if method == "syd":
        denominator = life * (life + 1.0) / 2.0
        return [depreciable * max(life - k, 0.0) / denominator for k in range(1, periods + 1)], life, salvage

    if method == "declining":
        geometric_rate = min(max(float(factor or 1.0), 1.0) / life, 1.0)
        result, base = [], depreciable
        for k in range(1, periods + 1):
            expense = min(base, max(base * geometric_rate, base / max(life - k + 1.0, 1e-9)))
            result.append(expense)
            base -= expense
        return result, life, salvage

    annual = depreciable / life if life > 0 else 0.0
    return [annual] * periods, life, salvage


def _accumulated(years: float, expenses: Sequence[float]) -> float:
    total = 0.0
    for index, expense in enumerate(expenses):
        if years >= index + 1:
            total += expense
        elif years > index:
            total += expense * (years - index)
            break
        else:
            break
    return total


def depreciation_schedule(
    purchase_cost: float,
    purchase_date: Any,
    method: str = "linear",
    annual_rate: float = 10.0,
    salvage_rate: float = 0.05,
    factor: float = 2.0,
    as_of: Any = None,
) -> Dict[str, Any]:
    if method not in METHODS:
        method = "linear"
    cost = max(float(purchase_cost or 0.0), 0.0)
    today = _as_date(as_of) if as_of is not None else date.today()
    years = max((today - _as_date(purchase_date)).days, 0) / DAYS_PER_YEAR
    expenses, life, salvage = _expenses(cost, method, annual_rate, salvage_rate, factor)
    depreciable = max(cost - salvage, 0.0)

    def accumulated(t: float) -> float:
        return min(_accumulated(t, expenses), depreciable)

    schedule = []
    for year in range(0, len(expenses) + 1):
        closing = cost - accumulated(float(year))
        opening = cost - accumulated(float(year - 1)) if year > 0 else cost
        schedule.append({
            "year": year,
            "opening_value": round(opening, 2),
            "expense": round(max(opening - closing, 0.0), 2),
            "closing_value": round(closing, 2),
        })

    depreciated = accumulated(years)
    return {
        "method": method,
        "annual_rate": round(float(annual_rate or 0.0), 2),
        "salvage_rate": round(float(salvage_rate or 0.0), 4),
        "salvage_value": round(salvage, 2),
        "factor": round(float(factor or 1.0), 2),
        "useful_life": round(life, 2),
        "years_in_use": round(years, 2),
        "schedule": schedule,
        "depreciated_amount": round(depreciated, 2),
        "residual_value": round(cost - depreciated, 2),
        "depreciation_percent": round(depreciated / cost * 100.0, 2) if cost > 0 else 0.0,
    }


def descriptive_stats(values: Sequence[float]) -> Dict[str, float]:
    xs = [float(v) for v in values]
    n = len(xs)
    if n == 0:
        return {key: 0.0 for key in ("count", "mean", "median", "variance", "std_dev", "cv", "min", "max", "skewness", "excess_kurtosis", "ci95_lower", "ci95_upper")}
    mean = sum(xs) / n
    variance = sum((x - mean) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    std = sqrt(variance)
    m2 = sum((x - mean) ** 2 for x in xs) / n
    m3 = sum((x - mean) ** 3 for x in xs) / n
    m4 = sum((x - mean) ** 4 for x in xs) / n
    margin = 1.96 * std / sqrt(n)
    return {
        "count": n,
        "mean": round(mean, 2),
        "median": round(median(xs), 2),
        "variance": round(variance, 2),
        "std_dev": round(std, 2),
        "cv": round(std / mean * 100.0, 2) if mean else 0.0,
        "min": round(min(xs), 2),
        "max": round(max(xs), 2),
        "skewness": round(m3 / (m2 ** 1.5), 4) if m2 > 0 else 0.0,
        "excess_kurtosis": round(m4 / (m2 ** 2) - 3.0, 4) if m2 > 0 else 0.0,
        "ci95_lower": round(mean - margin, 2),
        "ci95_upper": round(mean + margin, 2),
    }


def gini(values: Sequence[float]) -> float:
    xs = sorted(max(float(v), 0.0) for v in values)
    n, total = len(xs), sum(xs)
    if n == 0 or total <= 0:
        return 0.0
    weighted = sum((i + 1) * v for i, v in enumerate(xs))
    return round(2.0 * weighted / (n * total) - (n + 1.0) / n, 4)


def hhi(values: Sequence[float]) -> float:
    total = sum(max(float(v), 0.0) for v in values)
    if total <= 0:
        return 0.0
    return round(sum((v / total) ** 2 for v in values) * 10000.0, 1)


def pareto(pairs: Sequence[tuple[str, float]], threshold: float = 0.8) -> Dict[str, Any]:
    ordered = sorted(((str(a), max(float(v), 0.0)) for a, v in pairs), key=lambda p: p[1], reverse=True)
    total, n = sum(v for _, v in ordered), len(ordered)
    if n == 0 or total <= 0:
        return {"threshold_percent": 80.0, "assets_count": 0, "assets_percent": 0.0, "value_percent": 0.0}
    running, count = 0.0, 0
    for _, value in ordered:
        running += value
        count += 1
        if running >= threshold * total:
            break
    return {
        "threshold_percent": threshold * 100,
        "assets_count": count,
        "assets_percent": round(count / n * 100.0, 1),
        "value_percent": round(running / total * 100.0, 1),
    }


def topsis(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(items)
    if n == 0:
        return {"criteria": [], "ranking": []}
    matrix = [[max(float(item.get(k) or 0.0), 0.0) for k, _, _ in CRITERIA] for item in items]
    normalized: List[List[float]] = []
    for c, (_, _, direction) in enumerate(CRITERIA):
        col = [row[c] for row in matrix]
        maximum, minimum = max(col), min(col)
        norm_col = []
        for value in col:
            if direction == "benefit":
                norm_col.append(value / maximum if maximum > 0 else 0.0)
            else:
                norm_col.append(minimum / value if value > 0 else 1.0)
        normalized.append(norm_col)

    divergences = []
    for col in normalized:
        total = sum(col)
        if total <= 0 or n <= 1:
            divergences.append(0.0)
        else:
            divergences.append(max(1.0 - -sum((p / total) * log(p / total) for p in col if p > 0) / log(n), 0.0))
    weight_sum = sum(divergences)
    weights = [d / weight_sum for d in divergences] if weight_sum > 0 else [1.0 / len(divergences)] * len(divergences)

    weighted = [[normalized[c][i] * weights[c] for c in range(len(CRITERIA))] for i in range(n)]
    ideal, anti = [], []
    for c, (_, _, direction) in enumerate(CRITERIA):
        col = [row[c] for row in weighted]
        ideal.append(max(col) if direction == "benefit" else min(col))
        anti.append(min(col) if direction == "benefit" else max(col))

    ranking = []
    for i, item in enumerate(items):
        d_plus = sqrt(sum((weighted[i][c] - ideal[c]) ** 2 for c in range(len(CRITERIA))))
        d_minus = sqrt(sum((weighted[i][c] - anti[c]) ** 2 for c in range(len(CRITERIA))))
        score = d_minus / (d_plus + d_minus) if d_plus + d_minus > 0 else 0.0
        ranking.append({
            "id": item.get("id", ""),
            "inventory_number": item.get("inventory_number", ""),
            "name": item.get("name", ""),
            "score": round(score, 4),
            "wear": round(float(item.get("wear") or 0.0), 2),
        })
    ranking.sort(key=lambda row: row["score"], reverse=True)
    for rank, row in enumerate(ranking, 1):
        row["rank"] = rank
    return {
        "criteria": [{"key": k, "label": label, "direction": direction, "weight": round(w, 4)} for (k, label, direction), w in zip(CRITERIA, weights)],
        "ranking": ranking,
    }


def forecast(items: Sequence[Dict[str, Any]], months: int = 12, method: str = "linear") -> Dict[str, Any]:
    months = max(1, min(int(months or 12), 60))
    if method not in METHODS:
        method = "linear"
    base = date.today()
    series = []
    for month in range(months + 1):
        as_of = add_months(base, month)
        total = sum(depreciation_schedule(
            item.get("purchase_cost", 0.0), item.get("purchase_date", base),
            method, item.get("annual_rate", 10.0), as_of=as_of,
        )["residual_value"] for item in items)
        series.append({"month": month, "residual_value": round(total, 2)})

    n = len(series)
    xs = [float(p["month"]) for p in series]
    ys = [p["residual_value"] for p in series]
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx > 0 else 0.0
    intercept = my - slope * mx
    residuals = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    sse = sum(r ** 2 for r in residuals)
    sst = sum((y - my) ** 2 for y in ys)
    sigma = sqrt(sse / (n - 2)) if n > 2 else 0.0
    predicted = intercept + slope * months
    error = sigma * sqrt(1.0 + 1.0 / n + (months - mx) ** 2 / sxx) if sxx > 0 and n > 2 else 0.0
    return {
        "method": method,
        "months": months,
        "series": series,
        "trend": {
            "monthly_slope": round(slope, 2),
            "intercept": round(intercept, 2),
            "r_squared": round(1.0 - sse / sst, 4) if sst > 0 else 1.0,
        },
        "forecast": {
            "month": months,
            "residual_value": round(predicted, 2),
            "lower_95": round(predicted - 1.96 * error, 2),
            "upper_95": round(predicted + 1.96 * error, 2),
        },
    }


def _rates(db: Session) -> Dict[str, float]:
    rates = {}
    for category in db.query(Category).all():
        rate = getattr(category, "depreciation_rate", None)
        rates[category.id] = float(rate) if rate is not None else DEFAULT_RATES.get(category.name, 10.0)
    return rates


def collect(db: Session) -> List[Dict[str, Any]]:
    rates = _rates(db)
    departments = {d.id: d.name for d in db.query(Department).all()}
    categories = {c.id: c.name for c in db.query(Category).all()}
    result = []
    for asset in db.query(Asset).all():
        if asset.status in ("WRITTEN_OFF", "LOST"):
            continue
        rate = rates.get(asset.category_id, 10.0)
        calc = depreciation_schedule(asset.purchase_cost, asset.purchase_date, "linear", rate)
        condition = str(asset.condition)
        cost = float(asset.purchase_cost or 0.0)
        result.append({
            "id": asset.id,
            "inventory_number": asset.inventory_number,
            "name": asset.name,
            "purchase_cost": cost,
            "purchase_date": asset.purchase_date,
            "annual_rate": rate,
            "category": categories.get(asset.category_id, "Невідома"),
            "department": departments.get(asset.department_id, "Не призначено"),
            "condition": condition,
            "years_in_use": calc["years_in_use"],
            "residual_value": calc["residual_value"],
            "wear": calc["depreciation_percent"],
            "residual_ratio": calc["residual_value"] / cost if cost else 0.0,
            "condition_score": CONDITION_SCORES.get(condition, 50.0),
        })
    return result


def overview(db: Session) -> Dict[str, Any]:
    assets = collect(db)
    values = [a["purchase_cost"] for a in assets]
    by_department: Dict[str, float] = {}
    for a in assets:
        by_department[a["department"]] = by_department.get(a["department"], 0.0) + a["purchase_cost"]
    return {
        "descriptive": descriptive_stats(values),
        "gini": gini(values),
        "hhi_by_department": hhi(list(by_department.values())),
        "pareto": pareto([(a["name"], a["purchase_cost"]) for a in assets]),
        "by_department_value": {k: round(v, 2) for k, v in sorted(by_department.items(), key=lambda p: -p[1])},
        "total_residual_value": round(sum(a["residual_value"] for a in assets), 2),
    }


def ranking(db: Session, limit: int = 10) -> Dict[str, Any]:
    result = topsis(collect(db))
    if limit > 0:
        result["ranking"] = result["ranking"][:limit]
    return result


def forecast_for_db(db: Session, months: int = 12, method: str = "linear") -> Dict[str, Any]:
    return forecast(collect(db), months, method)


def schedule_for_asset(
    db: Session, asset_id: str, method: str = "linear", salvage_rate: float = 0.05, factor: float = 2.0
) -> Dict[str, Any] | None:
    clean = (asset_id or "").strip().strip("[]").strip()
    asset = db.query(Asset).filter(Asset.id == clean).first()
    if not asset:
        asset = db.query(Asset).filter(Asset.inventory_number == clean).first()
    if not asset:
        return None
    rate = _rates(db).get(asset.category_id, 10.0)
    return depreciation_schedule(asset.purchase_cost, asset.purchase_date, method, rate, salvage_rate, factor)
