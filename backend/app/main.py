import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from .database.session import Base, engine, SessionLocal
from .services.auth_service import create_admin_if_needed
from .services.depreciation_service import DEFAULT_RATES, apply_default_rates
from .api import (
    auth_router,
    assets_router,
    departments_router,
    categories_router,
    employees_router,
    movements_router,
    disposals_router,
    statistics_router,
    depreciation_router,
    analytics_router,
)


def ensure_depreciation_column():
    db = SessionLocal()
    try:
        db.execute(text("ALTER TABLE categories ADD COLUMN depreciation_rate FLOAT DEFAULT 10.0"))
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def ensure_asset_indexes():
    db = SessionLocal()
    try:
        db.execute(text("CREATE INDEX IF NOT EXISTS ix_assets_category_id ON assets (category_id)"))
        db.execute(text("CREATE INDEX IF NOT EXISTS ix_assets_department_id ON assets (department_id)"))
        db.execute(text("CREATE INDEX IF NOT EXISTS ix_assets_status ON assets (status)"))
        db.execute(text("CREATE INDEX IF NOT EXISTS ix_assets_condition ON assets (condition)"))
        db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def ensure_demo_movement():
    db = SessionLocal()
    try:
        from .models.asset import Asset
        from .models.asset_movement import AssetMovement

        asset = db.query(Asset).filter(Asset.inventory_number == "INV-001").first()
        if not asset:
            return
        exists = db.query(AssetMovement).filter(AssetMovement.asset_id == asset.id).first()
        if exists:
            return
        db.add(AssetMovement(
            id=str(uuid.uuid4())[:8],
            asset_id=asset.id,
            from_location="Склад",
            to_location="Кабінет 101",
            from_department_id=None,
            to_department_id=asset.department_id,
            responsible_employee_id=asset.responsible_employee_id,
            movement_date="2023-02-01",
            reason="Введення в експлуатацію",
        ))
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Demo movement error: {e}")
    finally:
        db.close()


def seed_data():
    db = SessionLocal()
    try:
        from .models.department import Department
        from .models.category import Category
        from .models.employee import Employee
        from .models.asset import Asset

        if db.query(Department).count() > 0:
            return

        depts = [
            ("IT-відділ", "Відділ інформаційних технологій"),
            ("Бухгалтерія", "Бухгалтерський відділ"),
            ("Відділ кадрів", "Відділ кадрів та персоналу"),
            ("Адміністрація", "Адміністративний відділ"),
            ("Виробничий відділ", "Виробничий підрозділ"),
        ]
        dept_ids = {}
        for name, desc in depts:
            did = str(uuid.uuid4())[:8]
            dept_ids[name] = did
            db.add(Department(id=did, name=name, description=desc))

        cats = [
            ("Комп'ютерна техніка", "Комп'ютери, ноутбуки, периферія"),
            ("Офісні меблі", "Стільці, столи, шафи"),
            ("Транспорт", "Автомобілі та техніка"),
            ("Побутова техніка", "Побутові прилади"),
            ("Обладнання", "Виробниче обладнання"),
            ("Інше", "Інші види майна"),
        ]
        cat_ids = {}
        for name, desc in cats:
            cid = str(uuid.uuid4())[:8]
            cat_ids[name] = cid
            db.add(Category(
                id=cid,
                name=name,
                description=desc,
                depreciation_rate=DEFAULT_RATES.get(name, 10.0),
            ))

        employees_data = [
            ("Петренко Іван Олександрович", "Інженер-програміст", "IT-відділ", "+380501234567", "petrenko@enterprise.ua"),
            ("Сидорова Марія Петрівна", "Бухгалтер", "Бухгалтерія", "+380501234568", "sydorova@enterprise.ua"),
            ("Коваленко Олег Миколайович", "Менеджер", "Відділ кадрів", "+380501234569", "kovalenko@enterprise.ua"),
            ("Шевченко Тетяна Іванівна", "Директор", "Адміністрація", "+380501234570", "shevchenko@enterprise.ua"),
            ("Бондаренко Андрій Сергійович", "Оператор", "Виробничий відділ", "+380501234571", "bondarenko@enterprise.ua"),
        ]
        emp_ids = {}
        for name, pos, dept, phone, email in employees_data:
            eid = str(uuid.uuid4())[:8]
            emp_ids[name] = eid
            db.add(Employee(id=eid, full_name=name, position=pos, department_id=dept_ids[dept], phone=phone, email=email))

        assets_data = [
            ("INV-001", "Ноутбук Dell Latitude 5520", "Комп'ютерна техніка", "2023-01-15", 32000.0, 28000.0, "GOOD", "Кабінет 101", "IT-відділ", "Петренко Іван Олександрович"),
            ("INV-002", "Стіл офісний дерев'яний", "Офісні меблі", "2022-06-10", 8500.0, 7000.0, "GOOD", "Кабінет 102", "Бухгалтерія", "Сидорова Марія Петрівна"),
            ("INV-003", "Принтер HP LaserJet Pro", "Комп'ютерна техніка", "2023-03-20", 15000.0, 12000.0, "SATISFACTORY", "Кабінет 101", "IT-відділ", "Петренко Іван Олександрович"),
            ("INV-004", "Стілець офісний обертовий", "Офісні меблі", "2022-09-05", 5200.0, 4000.0, "GOOD", "Кабінет 103", "Адміністрація", "Шевченко Тетяна Іванівна"),
            ("INV-005", "Комп'ютерний стіл ergonomic", "Офісні меблі", "2023-07-01", 12000.0, 11000.0, "NEW", "Кабінет 104", "Відділ кадрів", "Коваленко Олег Миколайович"),
            ("INV-006", "Монітор Samsung 27\"", "Комп'ютерна техніка", "2023-02-10", 11000.0, 9500.0, "GOOD", "Кабінет 101", "IT-відділ", "Петренко Іван Олександрович"),
            ("INV-007", "Мікрохвильова піч Samsung", "Побутова техніка", "2022-11-20", 4500.0, 3000.0, "SATISFACTORY", "Кухня", "Адміністрація", "Шевченко Тетяна Іванівна"),
            ("INV-008", "Зварювальний апарат", "Обладнання", "2023-05-15", 25000.0, 22000.0, "GOOD", "Майстерня", "Виробничий відділ", "Бондаренко Андрій Сергійович"),
            ("INV-009", "Ноутбук Lenovo ThinkPad", "Комп'ютерна техніка", "2023-08-01", 35000.0, 33000.0, "NEW", "Кабінет 103", "IT-відділ", "Петренко Іван Олександрович"),
            ("INV-010", "Пральна машина LG", "Побутова техніка", "2021-03-10", 18000.0, 10000.0, "POOR", "Кухня", "Адміністрація", "Шевченко Тетяна Іванівна"),
        ]
        for inv, name, cat_name, date, cost, cur_val, cond, loc, dept_name, emp_name in assets_data:
            aid = str(uuid.uuid4())[:8]
            db.add(Asset(
                id=aid,
                inventory_number=inv,
                name=name,
                category_id=cat_ids[cat_name],
                purchase_date=date,
                purchase_cost=cost,
                current_value=cur_val,
                condition=cond,
                location=loc,
                department_id=dept_ids[dept_name],
                responsible_employee_id=emp_ids[emp_name],
                status="ACTIVE",
            ))

        db.commit()
        print("Seed data created successfully")
    except Exception as e:
        db.rollback()
        print(f"Seed data error: {e}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    ensure_depreciation_column()
    ensure_asset_indexes()
    create_admin_if_needed(SessionLocal(), "admin123")
    seed_data()
    db = SessionLocal()
    try:
        apply_default_rates(db)
    finally:
        db.close()
    ensure_demo_movement()
    yield


app = FastAPI(
    title="Інформаційна система управління майном підприємства з інтеграцією MCP-сервера",
    description="API для управління майном підприємства: облік, амортизація, математична аналітика та MCP-доступ для мовних моделей",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(assets_router, prefix="/api")
app.include_router(departments_router, prefix="/api")
app.include_router(categories_router, prefix="/api")
app.include_router(employees_router, prefix="/api")
app.include_router(movements_router, prefix="/api")
app.include_router(disposals_router, prefix="/api")
app.include_router(statistics_router, prefix="/api")
app.include_router(depreciation_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
