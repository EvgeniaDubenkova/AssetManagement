from mcp.server.fastmcp import FastMCP

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from tools import analytics
from tools import (
    get_all_assets,
    get_asset_by_id,
    search_assets,
    sort_assets,
    get_all_employees,
    search_employees,
    get_all_departments,
    get_asset_movements,
    get_statistics,
    get_depreciation_report,
)

mcp = FastMCP(
    "Enterprise Assets MCP Server",
    instructions="MCP-сервер інформаційної системи управління майном підприємства. Надає дані та математичну аналітику: моделі амортизації, статистику, індекси концентрації, рейтинг TOPSIS та прогноз залишкової вартості.",
)


@mcp.tool(annotations={"readOnlyHint": True})
def get_assets() -> str:
    """Отримати список всього майна підприємства. Повертає повний список активів з деталями."""
    db = SessionLocal()
    try:
        assets = get_all_assets(db)
        if not assets:
            return "Майно не знайдено в базі даних."
        lines = [f"📦 Знайдено {len(assets)} одиниць майна:\n"]
        for a in assets:
            status_emoji = {"ACTIVE": "✅", "IN_REPAIR": "🔧", "WRITTEN_OFF": "❌", "LOST": "⚠️", "TRANSFERRED": "🔄"}.get(a["status"], "❓")
            lines.append(f"{status_emoji} [{a['inventory_number']}] {a['name']}")
            lines.append(f"   Категорія: {a['category']} | Вартість: {a['purchase_cost']:,} ₴")
            lines.append(f"   Підрозділ: {a['department']} | Місце: {a['location']}")
            lines.append(f"   Стан: {a['condition']} | Статус: {a['status']}")
            lines.append("")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_asset(asset_id: str) -> str:
    """Отримати детальну інформацію про конкретну одиницю майна за ID або інвентарним номером."""
    db = SessionLocal()
    try:
        asset = get_asset_by_id(db, asset_id)
        if not asset:
            return f"Майно з ID/номером '{asset_id}' не знайдено."
        lines = [
            f"📦 Деталі майна: {asset['name']}",
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            f"ID: {asset['id']}",
            f"Інвентарний номер: {asset['inventory_number']}",
            f"Назва: {asset['name']}",
            f"Опис: {asset['description'] or 'Відсутній'}",
            f"Категорія: {asset['category']}",
            f"Дата закупівлі: {asset['purchase_date']}",
            f"Вартість закупівлі: {asset['purchase_cost']:,} ₴",
            f"Поточна вартість: {asset['current_value']:,} ₴" if asset['current_value'] else "Поточна вартість: не визначена",
            f"Стан: {asset['condition']}",
            f"Місцезнаходження: {asset['location']}",
            f"Підрозділ: {asset['department']}",
            f"Відповідальна особа: {asset['responsible']}",
            f"Статус: {asset['status']}",
        ]
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def search_assets_tool(
    search_term: str = "",
    category: str = "",
    department: str = "",
    status: str = "",
    condition: str = "",
) -> str:
    """Пошук майна за різними критеріями. Можна шукати за назвою, категорією, підрозділом, статусом або станом.

    Args:
        search_term: Текст для пошуку за назвою, номером або описом
        category: Назва категорії (напр. "Комп'ютерна техніка")
        department: Назва підрозділу (напр. "IT-відділ")
        status: Статус (ACTIVE, IN_REPAIR, WRITTEN_OFF, LOST, TRANSFERRED)
        condition: Стан (NEW, GOOD, SATISFACTORY, POOR, BAD)
    """
    db = SessionLocal()
    try:
        assets = search_assets(db, search_term, category, department, status, condition)
        if not assets:
            return "За вказаними критеріями майно не знайдено."
        lines = [f"🔍 Знайдено {len(assets)} одиниць майна:\n"]
        for a in assets:
            status_emoji = {"ACTIVE": "✅", "IN_REPAIR": "🔧", "WRITTEN_OFF": "❌", "LOST": "⚠️", "TRANSFERRED": "🔄"}.get(a["status"], "❓")
            lines.append(f"{status_emoji} [{a['inventory_number']}] {a['name']}")
            lines.append(f"   Категорія: {a['category']} | Вартість: {a['purchase_cost']:,} ₴")
            lines.append(f"   Підрозділ: {a['department']} | Стан: {a['condition']}")
            lines.append("")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def sort_assets_tool(field: str = "name", order: str = "asc") -> str:
    """Відсортувати майно за вказаним полем.

    Args:
        field: Поле для сортування: name, purchase_cost, purchase_date, inventory_number, condition, status
        order: Порядок сортування: asc (за зростанням) або desc (за спаданням)
    """
    db = SessionLocal()
    try:
        assets = sort_assets(db, field, order)
        if not assets:
            return "Майно не знайдено."
        order_label = "за зростанням" if order == "asc" else "за спаданням"
        lines = [f"📊 Майно, відсортоване за {field} ({order_label}):\n"]
        for i, a in enumerate(assets, 1):
            lines.append(f"{i}. [{a['inventory_number']}] {a['name']} — {a['purchase_cost']:,} ₴ ({a['department']})")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_employees() -> str:
    """Отримати список всіх працівників підприємства."""
    db = SessionLocal()
    try:
        employees = get_all_employees(db)
        if not employees:
            return "Працівників не знайдено."
        lines = [f"👥 Знайдено {len(employees)} працівників:\n"]
        for e in employees:
            lines.append(f"• {e['full_name']} — {e['position']} ({e['department']})")
            lines.append(f"  Телефон: {e['phone']} | Email: {e['email']}")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def search_employees_tool(search_term: str = "", department: str = "") -> str:
    """Пошук працівників за ПІБ, посадою або підрозділом.

    Args:
        search_term: Текст для пошуку за ПІБ або посадою
        department: Назва підрозділу
    """
    db = SessionLocal()
    try:
        employees = search_employees(db, search_term, department)
        if not employees:
            return "Працівників за вказаними критеріями не знайдено."
        lines = [f"🔍 Знайдено {len(employees)} працівників:\n"]
        for e in employees:
            lines.append(f"• {e['full_name']} — {e['position']} ({e['department']})")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_departments() -> str:
    """Отримати список всіх підрозділів підприємства."""
    db = SessionLocal()
    try:
        departments = get_all_departments(db)
        if not departments:
            return "Підрозділів не знайдено."
        lines = [f"🏢 Знайдено {len(departments)} підрозділів:\n"]
        for d in departments:
            lines.append(f"• {d['name']} — {d['description']}")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_asset_movements_tool(asset_id: str = "") -> str:
    """Отримати історію переміщень майна. Можна фільтрувати за ID майна.

    Args:
        asset_id: ID майна для фільтрації (порожньо для всіх переміщень)
    """
    db = SessionLocal()
    try:
        movements = get_asset_movements(db, asset_id)
        if not movements:
            return "Переміщень не знайдено."
        lines = [f"📋 Знайдено {len(movements)} переміщень:\n"]
        for m in movements:
            lines.append(f"📅 {m['date']}: {m['asset']}")
            lines.append(f"   {m['from']} → {m['to']}")
            if m['reason']:
                lines.append(f"   Причина: {m['reason']}")
            lines.append("")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_statistics_tool() -> str:
    """Отримати статистику по майну підприємства: загальна кількість, вартість, розподіл за категоріями та підрозділами."""
    db = SessionLocal()
    try:
        stats = get_statistics(db)
        lines = [
            "📊 Статистика майна підприємства",
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            f"📦 Всього майна: {stats['total_assets']}",
            f"💰 Загальна вартість: {stats['total_value']:,.2f} ₴",
            f"✅ Активне: {stats['active_assets']}",
            f"🔧 На ремонті: {stats['in_repair_assets']}",
            f"❌ Списано: {stats['written_off_assets']}",
            "",
            "📈 За категоріями:",
        ]
        for cat, count in stats["by_category"].items():
            lines.append(f"   • {cat}: {count}")
        lines.append("\n🏢 За підрозділами:")
        for dept, count in stats["by_department"].items():
            lines.append(f"   • {dept}: {count}")
        lines.append("\n🔍 За станом:")
        for cond, count in stats["by_condition"].items():
            lines.append(f"   • {cond}: {count}")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_analytics_overview() -> str:
    """Отримати математичну статистику розподілу вартості майна: середнє, медіану, стандартне відхилення, асиметрію, ексцес, 95% довірчий інтервал, індекси Джині та HHI, аналіз Парето."""
    db = SessionLocal()
    try:
        data = analytics.overview(db)
        stats = data["descriptive"]
        pareto_data = data["pareto"]
        lines = [
            "📐 Математична статистика майна підприємства",
            "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            f"Кількість активів: {stats['count']}",
            f"Середня вартість: {stats['mean']:,.2f} ₴ | Медіана: {stats['median']:,.2f} ₴",
            f"Стандартне відхилення: {stats['std_dev']:,.2f} ₴ | Коефіцієнт варіації: {stats['cv']}%",
            f"Діапазон: {stats['min']:,.2f} – {stats['max']:,.2f} ₴",
            f"Асиметрія: {stats['skewness']} | Ексцес: {stats['excess_kurtosis']}",
            f"95% ДІ середнього: [{stats['ci95_lower']:,.2f}; {stats['ci95_upper']:,.2f}] ₴",
            f"Індекс Джині: {data['gini']} | HHI за підрозділами: {data['hhi_by_department']}",
            f"Парето: {pareto_data['assets_count']} активів ({pareto_data['assets_percent']}%) формують {pareto_data['value_percent']}% вартості",
            "",
            "🏢 Вартість за підрозділами:",
        ]
        for name, value in data["by_department_value"].items():
            lines.append(f"   • {name}: {value:,.2f} ₴")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_asset_ranking(limit: int = 10) -> str:
    """Багатокритеріальний рейтинг майна методом TOPSIS з ентропійними вагами (знос, вік, стан, залишкова вартість)."""
    db = SessionLocal()
    try:
        data = analytics.ranking(db, limit)
        if not data["ranking"]:
            return "Майно для рейтингу не знайдено."
        criteria = " | ".join(f"{c['label']}: {c['weight']}" for c in data["criteria"])
        lines = [
            f"🏆 Рейтинг TOPSIS (топ {len(data['ranking'])})",
            f"Ентропійні ваги: {criteria}",
            "",
        ]
        for row in data["ranking"]:
            lines.append(
                f"{row['rank']}. [{row['inventory_number']}] {row['name']} — "
                f"оцінка {row['score']} (знос {row['wear']}%)"
            )
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_depreciation_forecast(months: int = 12, method: str = "linear") -> str:
    """Прогноз залишкової вартості всього майна на `months` місяців методом лінійної регресії з 95% довірчим інтервалом.

    Args:
        months: Горизонт прогнозу, від 1 до 60 місяців
        method: Модель зносу — linear (лінійна), declining (прискорена) або syd (сума років)
    """
    db = SessionLocal()
    try:
        data = analytics.forecast_for_db(db, months, method)
        trend = data["trend"]
        prediction = data["forecast"]
        lines = [
            f"📈 Прогноз залишкової вартості на {data['months']} міс. (модель: {data['method']})",
            f"Поточне значення: {data['series'][0]['residual_value']:,.2f} ₴",
            f"Тренд: {trend['monthly_slope']:,.2f} ₴/міс | R² = {trend['r_squared']}",
            f"Прогноз: {prediction['residual_value']:,.2f} ₴",
            f"95% інтервал: [{prediction['lower_95']:,.2f}; {prediction['upper_95']:,.2f}] ₴",
            "",
            "Контрольні точки:",
        ]
        for point in data["series"][::max(1, len(data["series"]) // 6)]:
            lines.append(f"   Місяць {point['month']}: {point['residual_value']:,.2f} ₴")
        return "\n".join(lines)
    finally:
        db.close()


@mcp.tool(annotations={"readOnlyHint": True})
def get_depreciation_schedule(asset_id: str, method: str = "linear", salvage_rate: float = 0.05, factor: float = 2.0) -> str:
    """Річний графік амортизації однієї одиниці майна за обраною математичною моделлю.

    Args:
        asset_id: ID або інвентарний номер майна
        method: linear — лінійна, declining — прискорена геометрична, syd — сума років
        salvage_rate: Частка ліквідаційної вартості (0–0.95)
        factor: Коефіцієнт прискорення для геометричного методу (1–3)
    """
    db = SessionLocal()
    try:
        result = analytics.schedule_for_asset(db, asset_id, method, salvage_rate, factor)
        if not result:
            return f"Майно з ID/номером '{asset_id}' не знайдено."
        lines = [
            f"📉 Графік амортизації: {method}",
            f"Термін служби: {result['useful_life']} років | Вже використано: {result['years_in_use']} років",
            f"Ліквідаційна вартість: {result['salvage_value']:,.2f} ₴",
            f"Списано: {result['depreciated_amount']:,.2f} ₴ ({result['depreciation_percent']}%)",
            f"Залишкова вартість: {result['residual_value']:,.2f} ₴",
            "",
            "Рік | Початкова | Списання | Кінцева",
        ]
        for row in result["schedule"]:
            lines.append(
                f"{row['year']:>3} | {row['opening_value']:>10,.2f} | {row['expense']:>9,.2f} | {row['closing_value']:>10,.2f}"
            )
        return "\n".join(lines)
    finally:
        db.close()


def main():
    mcp.run(transport="stdio")


@mcp.tool(annotations={"readOnlyHint": True})
def get_depreciation(category: str = "", department: str = "", asset_id: str = "") -> str:
    """Розрахувати знос та залишкову вартість майна. Повертає список, відсортований від найбільш зношеного.

    Args:
        category: Назва категорії для фільтрації (напр. "Комп'ютерна техніка")
        department: Назва підрозділу для фільтрації (напр. "IT-відділ")
        asset_id: ID або інвентарний номер конкретної одиниці майна
    """
    db = SessionLocal()
    try:
        items = get_depreciation_report(db, category, department, asset_id)
        if not items:
            return "Майно за вказаними критеріями не знайдено."
        lines = [f"📉 Знос майна (від найбільшого): знайдено {len(items)} одиниць\n"]
        for i, a in enumerate(items, 1):
            lines.append(f"{i}. [{a['inventory_number']}] {a['name']}")
            lines.append(f"   Категорія: {a['category']} | Підрозділ: {a['department']}")
            lines.append(f"   Початкова вартість: {a['purchase_cost']:,} ₴ | Років у використанні: {a['years_in_use']}")
            lines.append(f"   Знос: {a['depreciated_amount']:,} ₴ ({a['depreciation_percent']}%) | Залишкова вартість: {a['residual_value']:,} ₴")
            lines.append("")
        return "\n".join(lines)
    finally:
        db.close()


if __name__ == "__main__":
    main()
