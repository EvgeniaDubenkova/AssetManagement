"""Математичні моделі аналізу майна підприємства.

Модуль містить:
  * кілька моделей амортизації (лінійна, прискорена геометрична, сума років);
  * описову статистику та індекси концентрації (Джіні, HHI, Парето);
  * багатокритеріальний рейтинг TOPSIS з ентропійними вагами;
  * регресійний прогноз залишкової вартості з довірчим інтервалом.

Функції, що не працюють з БД, є чистими — їх можна перевіряти окремо в тестах.
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from math import log, sqrt
from statistics import median
from typing import Any, Dict, List, Sequence

from sqlalchemy.orm import Session

from ..models.asset import Asset, AssetStatus
from .depreciation_service import get_category_rates, years_in_use

DAYS_PER_YEAR = 365.25

DEPRECIATION_METHODS: Dict[str, Dict[str, str]] = {
    "linear": {
        "label": "Лінійний",
        "formula": "A_t = (C - S) / T",
        "description": "Рівномірне списання вартості, що амортизується, протягом терміну служби T.",
    },
    "declining": {
        "label": "Прискорений геометричний",
        "formula": "A_t = B_(t-1) · (k / T), перехід на лінійний метод",
        "description": "Зменшуваний залишок з коефіцієнтом прискорення k; автоматичний перехід на лінійний метод, коли він дає більше списання.",
    },
    "syd": {
        "label": "Сума років (SYD)",
        "formula": "A_t = (C - S) · (T - t + 1) / [T·(T+1)/2]",
        "description": "Прискорений метод з лінійним зменшенням річної норми списання.",
    },
}

CONDITION_SCORES: Dict[str, float] = {
    "NEW": 100.0,
    "GOOD": 85.0,
    "SATISFACTORY": 65.0,
    "POOR": 35.0,
    "BAD": 10.0,
}

TOPSIS_CRITERIA = [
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
    """Додає календарні місяці без зовнішніх бібліотек."""
    total = start.year * 12 + (start.month - 1) + months
    year, month0 = divmod(total, 12)
    month = month0 + 1
    day = min(start.day, monthrange(year, month)[1])
    return date(year, month, day)


def useful_life(annual_rate: float, minimum: float = 1.0) -> float:
    """Термін корисного використання у роках, виведений з річної норми амортизації."""
    return max(float(minimum), 100.0 / max(float(annual_rate or 0.0), 1.0))


def _yearly_base_expenses(
    cost: float, method: str, annual_rate: float, salvage_rate: float, factor: float
) -> tuple[List[float], float, float]:
    """Повні річні суми списання та довжина останнього (неповного) року."""
    life = useful_life(annual_rate)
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
        return [
            depreciable * max(life - k, 0.0) / denominator for k in range(1, periods + 1)
        ], life, salvage

    if method == "declining":
        rate = min(max(float(factor or 1.0), 1.0) / life, 1.0)
        expenses: List[float] = []
        remaining_base = depreciable
        for k in range(1, periods + 1):
            remaining_years = max(life - k + 1.0, 1e-9)
            declining = remaining_base * rate
            straight = remaining_base / remaining_years
            expense = min(remaining_base, max(declining, straight))
            expenses.append(expense)
            remaining_base -= expense
        return expenses, life, salvage

    # лінійний метод (typesafe fallback)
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
    purchase_date: str | date,
    method: str = "linear",
    annual_rate: float = 10.0,
    salvage_rate: float = 0.05,
    factor: float = 2.0,
    as_of: str | date | None = None,
) -> Dict[str, Any]:
    """Будує річний графік списання та поточні підсумки для однієї моделі."""
    if method not in DEPRECIATION_METHODS:
        method = "linear"
    cost = max(float(purchase_cost or 0.0), 0.0)
    today = _as_date(as_of) if as_of is not None else date.today()
    elapsed = _as_date(purchase_date)
    years = max((today - elapsed).days, 0) / DAYS_PER_YEAR

    expenses, life, salvage = _yearly_base_expenses(cost, method, annual_rate, salvage_rate, factor)
    depreciable = max(cost - salvage, 0.0)
    accumulated_at = lambda t: min(_accumulated(t, expenses), depreciable)

    schedule: List[Dict[str, float]] = []
    for year in range(0, len(expenses) + 1):
        closing = cost - accumulated_at(float(year))
        opening = cost - accumulated_at(float(year - 1)) if year > 0 else cost
        schedule.append({
            "year": year,
            "opening_value": round(opening, 2),
            "expense": round(max(opening - closing, 0.0), 2),
            "closing_value": round(closing, 2),
        })

    depreciated = accumulated_at(years)
    residual = cost - depreciated
    return {
        "method": method,
        "method_label": DEPRECIATION_METHODS[method]["label"],
        "formula": DEPRECIATION_METHODS[method]["formula"],
        "annual_rate": round(float(annual_rate or 0.0), 2),
        "factor": round(float(factor or 1.0), 2),
        "salvage_rate": round(float(salvage_rate or 0.0), 4),
        "salvage_value": round(salvage, 2),
        "useful_life": round(life, 2),
        "years_in_use": round(years, 2),
        "schedule": schedule,
        "depreciated_amount": round(depreciated, 2),
        "residual_value": round(residual, 2),
        "depreciation_percent": round(depreciated / cost * 100.0, 2) if cost > 0 else 0.0,
    }


def descriptive_stats(values: Sequence[float]) -> Dict[str, float]:
    """Моментні характеристики розподілу та 95% довірчий інтервал середнього."""
    xs = [float(v) for v in values]
    n = len(xs)
    if n == 0:
        return {key: 0.0 for key in (
            "count", "mean", "median", "variance", "std_dev", "cv", "min", "max",
            "skewness", "excess_kurtosis", "ci95_lower", "ci95_upper",
        )}
    mean = sum(xs) / n
    variance = sum((x - mean) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    std = sqrt(variance)
    m2 = sum((x - mean) ** 2 for x in xs) / n
    m3 = sum((x - mean) ** 3 for x in xs) / n
    m4 = sum((x - mean) ** 4 for x in xs) / n
    skewness = m3 / (m2 ** 1.5) if m2 > 0 else 0.0
    kurtosis = m4 / (m2 ** 2) - 3.0 if m2 > 0 else 0.0
    margin = 1.96 * std / sqrt(n) if n > 0 else 0.0
    return {
        "count": n,
        "mean": round(mean, 2),
        "median": round(median(xs), 2),
        "variance": round(variance, 2),
        "std_dev": round(std, 2),
        "cv": round(std / mean * 100.0, 2) if mean else 0.0,
        "min": round(min(xs), 2),
        "max": round(max(xs), 2),
        "skewness": round(skewness, 4),
        "excess_kurtosis": round(kurtosis, 4),
        "ci95_lower": round(mean - margin, 2),
        "ci95_upper": round(mean + margin, 2),
    }


def gini_coefficient(values: Sequence[float]) -> float:
    """Індекс Джині (0 — повна рівність, 1 — вся вартість в одному елементі)."""
    xs = sorted(max(float(v), 0.0) for v in values)
    n = len(xs)
    total = sum(xs)
    if n == 0 or total <= 0:
        return 0.0
    weighted = sum((index + 1) * value for index, value in enumerate(xs))
    return round(2.0 * weighted / (n * total) - (n + 1.0) / n, 4)


def herfindahl_index(values: Sequence[float]) -> float:
    """Індекс Герфіндаля-Гіршмана у стандартному масштабі 0…10000."""
    total = sum(max(float(v), 0.0) for v in values)
    if total <= 0:
        return 0.0
    return round(sum((v / total) ** 2 for v in values) * 10000.0, 1)


def pareto_analysis(pairs: Sequence[tuple[str, float]], threshold: float = 0.8) -> Dict[str, Any]:
    """Скільки елементів формують `threshold` частки сумарної вартості."""
    ordered = sorted(((str(label), max(float(value), 0.0)) for label, value in pairs), key=lambda p: p[1], reverse=True)
    total = sum(value for _, value in ordered)
    n = len(ordered)
    if n == 0 or total <= 0:
        return {"threshold_percent": round(threshold * 100, 1), "assets_count": 0, "assets_percent": 0.0, "value_percent": 0.0, "top": []}
    running = 0.0
    count = 0
    for _, value in ordered:
        running += value
        count += 1
        if running >= threshold * total:
            break
    return {
        "threshold_percent": round(threshold * 100, 1),
        "assets_count": count,
        "assets_percent": round(count / n * 100.0, 1),
        "value_percent": round(running / total * 100.0, 1),
        "top": [
            {"label": label, "value": round(value, 2), "share_percent": round(value / total * 100.0, 2)}
            for label, value in ordered[:5]
        ],
    }


def entropy_topsis(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """TOPSIS: ентропійні ваги критеріїв + відстань до ідеального/антиідеального рішення."""
    n = len(items)
    if n == 0:
        return {
            "method": "TOPSIS з ентропійними вагами",
            "criteria": [{"key": key, "label": label, "direction": direction, "weight": 0.0} for key, label, direction in TOPSIS_CRITERIA],
            "ranking": [],
        }

    matrix = [[max(float(item.get(key) or 0.0), 0.0) for key, _, _ in TOPSIS_CRITERIA] for item in items]
    normalized: List[List[float]] = []
    for column in range(len(TOPSIS_CRITERIA)):
        col = [row[column] for row in matrix]
        maximum, minimum = max(col), min(col)
        norm_col: List[float] = []
        for value in col:
            if TOPSIS_CRITERIA[column][2] == "benefit":
                norm_col.append(value / maximum if maximum > 0 else 0.0)
            else:
                norm_col.append(minimum / value if value > 0 else 1.0)
        normalized.append(norm_col)

    # transposed view: normalized[criterion][item]
    divergences: List[float] = []
    for col in normalized:
        column_sum = sum(col)
        if column_sum <= 0 or n <= 1:
            divergences.append(0.0)
            continue
        entropy = -sum((p / column_sum) * log(p / column_sum) for p in col if p > 0) / log(n)
        divergences.append(max(1.0 - entropy, 0.0))
    total_divergence = sum(divergences)
    weights = [d / total_divergence for d in divergences] if total_divergence > 0 else [1.0 / len(divergences)] * len(divergences)

    weighted = [
        [normalized[c][i] * weights[c] for c in range(len(TOPSIS_CRITERIA))]
        for i in range(n)
    ]
    ideal = []
    anti_ideal = []
    for c, (_, _, direction) in enumerate(TOPSIS_CRITERIA):
        col = [row[c] for row in weighted]
        if direction == "benefit":
            ideal.append(max(col))
            anti_ideal.append(min(col))
        else:
            ideal.append(min(col))
            anti_ideal.append(max(col))

    ranking = []
    for index, item in enumerate(items):
        d_plus = sqrt(sum((weighted[index][c] - ideal[c]) ** 2 for c in range(len(TOPSIS_CRITERIA))))
        d_minus = sqrt(sum((weighted[index][c] - anti_ideal[c]) ** 2 for c in range(len(TOPSIS_CRITERIA))))
        score = d_minus / (d_plus + d_minus) if (d_plus + d_minus) > 0 else 0.0
        ranking.append({
            "id": item.get("id", ""),
            "inventory_number": item.get("inventory_number", ""),
            "name": item.get("name", ""),
            "department": item.get("department", "Невідома"),
            "score": round(score, 4),
            "distance_to_ideal": round(d_plus, 4),
            "distance_to_anti_ideal": round(d_minus, 4),
            "wear": round(float(item.get("wear") or 0.0), 2),
            "residual_ratio": round(float(item.get("residual_ratio") or 0.0), 4),
        })
    ranking.sort(key=lambda row: row["score"], reverse=True)
    for rank, row in enumerate(ranking, 1):
        row["rank"] = rank

    return {
        "method": "TOPSIS з ентропійними вагами",
        "criteria": [
            {"key": key, "label": label, "direction": direction, "weight": round(weight, 4)}
            for (key, label, direction), weight in zip(TOPSIS_CRITERIA, weights)
        ],
        "ranking": ranking,
    }


def linear_regression(xs: Sequence[float], ys: Sequence[float]) -> Dict[str, Any]:
    """Звичайний метод найменших квадратів ( OLS ) з R² та оцінкою σ."""
    n = len(xs)
    if n < 2:
        value = ys[0] if ys else 0.0
        return {"slope": 0.0, "intercept": float(value), "r_squared": 0.0, "sigma": 0.0, "mean_x": 0.0, "sxx": 0.0}
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx > 0 else 0.0
    intercept = mean_y - slope * mean_x
    residuals = [y - (intercept + slope * x) for x, y in zip(xs, ys)]
    sse = sum(r ** 2 for r in residuals)
    sst = sum((y - mean_y) ** 2 for y in ys)
    r_squared = 1.0 - sse / sst if sst > 0 else 1.0
    sigma = sqrt(sse / (n - 2)) if n > 2 else 0.0
    return {
        "slope": slope,
        "intercept": intercept,
        "r_squared": r_squared,
        "sigma": sigma,
        "mean_x": mean_x,
        "sxx": sxx,
    }


def forecast_residual(
    items: Sequence[Dict[str, Any]], months: int = 12, method: str = "linear"
) -> Dict[str, Any]:
    """Прогноз сумарної залишкової вартості з 95% передбачним інтервалом."""
    months = max(1, min(int(months or 12), 60))
    if method not in DEPRECIATION_METHODS:
        method = "linear"
    base = date.today()
    series: List[Dict[str, float]] = []
    for month in range(months + 1):
        as_of = add_months(base, month)
        total = 0.0
        for item in items:
            result = depreciation_schedule(
                item.get("purchase_cost", 0.0),
                item.get("purchase_date", base),
                method=method,
                annual_rate=item.get("annual_rate", 10.0),
                as_of=as_of,
            )
            total += result["residual_value"]
        series.append({"month": month, "residual_value": round(total, 2)})

    xs = [float(point["month"]) for point in series]
    ys = [float(point["residual_value"]) for point in series]
    model = linear_regression(xs, ys)
    predicted = model["intercept"] + model["slope"] * months
    n = len(xs)
    if n > 2 and model["sxx"] > 0:
        standard_error = model["sigma"] * sqrt(1.0 + 1.0 / n + (months - model["mean_x"]) ** 2 / model["sxx"])
    else:
        standard_error = 0.0

    return {
        "method": method,
        "months": months,
        "series": series,
        "trend": {
            "monthly_slope": round(model["slope"], 2),
            "intercept": round(model["intercept"], 2),
            "r_squared": round(model["r_squared"], 4),
            "residual_std_dev": round(model["sigma"], 2),
        },
        "forecast": {
            "month": months,
            "residual_value": round(predicted, 2),
            "lower_95": round(predicted - 1.96 * standard_error, 2),
            "upper_95": round(predicted + 1.96 * standard_error, 2),
        },
        "current_value": series[0]["residual_value"],
    }


def collect_assets(db: Session) -> List[Dict[str, Any]]:
    """Готує вхідні дані для математичних моделей з поточними нормами амортизації."""
    from ..models.department import Department  # локальний імпорт уникає циклів

    rates = get_category_rates(db)
    departments = {d.id: d.name for d in db.query(Department).all()}
    result: List[Dict[str, Any]] = []
    for asset in db.query(Asset).filter(~Asset.status.in_([AssetStatus.WRITTEN_OFF, AssetStatus.LOST])).all():
        rate = rates.get(asset.category_id, 10.0)
        base = depreciation_schedule(asset.purchase_cost, asset.purchase_date, "linear", rate)
        condition = asset.condition.value if hasattr(asset.condition, "value") else str(asset.condition)
        result.append({
            "id": asset.id,
            "inventory_number": asset.inventory_number,
            "name": asset.name,
            "purchase_cost": float(asset.purchase_cost or 0.0),
            "purchase_date": asset.purchase_date,
            "annual_rate": rate,
            "department_id": asset.department_id,
            "department": departments.get(asset.department_id, "Не призначено"),
            "condition": condition,
            "years_in_use": years_in_use(asset.purchase_date),
            "residual_value": base["residual_value"],
            "wear": base["depreciation_percent"],
            "residual_ratio": base["residual_value"] / asset.purchase_cost if asset.purchase_cost else 0.0,
            "condition_score": CONDITION_SCORES.get(condition, 50.0),
        })
    return result


def get_analytics_overview(db: Session) -> Dict[str, Any]:
    assets = collect_assets(db)
    values = [item["purchase_cost"] for item in assets]
    by_department: Dict[str, float] = {}
    by_category: Dict[str, float] = {}
    for item in assets:
        by_department[item["department"]] = by_department.get(item["department"], 0.0) + item["purchase_cost"]
    from ..models.category import Category
    category_names = {c.id: c.name for c in db.query(Category).all()}
    for asset in db.query(Asset).all():
        name = category_names.get(asset.category_id, "Невідома")
        by_category[name] = by_category.get(name, 0.0) + float(asset.purchase_cost or 0.0)

    return {
        "descriptive": descriptive_stats(values),
        "gini": gini_coefficient(values),
        "hhi_by_department": herfindahl_index(list(by_department.values())),
        "pareto": pareto_analysis([(item["name"], item["purchase_cost"]) for item in assets]),
        "by_department_value": {key: round(value, 2) for key, value in sorted(by_department.items(), key=lambda p: -p[1])},
        "by_category_value": {key: round(value, 2) for key, value in sorted(by_category.items(), key=lambda p: -p[1])},
        "total_residual_value": round(sum(item["residual_value"] for item in assets), 2),
    }


def get_topsis_ranking(db: Session, limit: int = 0) -> Dict[str, Any]:
    result = entropy_topsis(collect_assets(db))
    if limit > 0:
        result["ranking"] = result["ranking"][:limit]
    return result


def get_forecast(db: Session, months: int = 12, method: str = "linear") -> Dict[str, Any]:
    return forecast_residual(collect_assets(db), months=months, method=method)
