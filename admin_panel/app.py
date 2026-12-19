
from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from services.security import verify_password
from config.settings import settings
from database.seed import seed
from database.db import SessionLocal
from models.models import Product, Order, AdminUser

from pathlib import Path
import shutil
import uuid


app = FastAPI(title="Demo Admin")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY
)

BASE = Path(__file__).resolve().parents[1]

(BASE / "uploads").mkdir(exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=BASE / "uploads"),
    name="uploads"
)

app.mount(
    "/static",
    StaticFiles(directory=BASE / "static"),
    name="static"
)

templates = Jinja2Templates(
    directory=str(BASE / "templates")
)


@app.on_event("startup")
def startup():
    seed()


def auth(req: Request):
    return req.session.get("admin") is True


# -------------------------
# Dashboard
# -------------------------

@app.get("/", response_class=HTMLResponse)
def home(req: Request):

    if not auth(req):
        return RedirectResponse("/login", 303)

    with SessionLocal() as db:

        products = db.query(Product).count()
        orders = db.query(Order).count()

        sales = sum(
            o.total
            for o in db.query(Order).filter(
                Order.status != "لغوشده"
            ).all()
        )

        recent = (
            db.query(Order)
            .order_by(Order.id.desc())
            .limit(8)
            .all()
        )

    return templates.TemplateResponse(
        request=req,
        name="dashboard.html",
        context={
            "brand": settings.BRAND_NAME,
            "products": products,
            "orders": orders,
            "sales": sales,
            "recent": recent
        }
    )


# -------------------------
# Login / Logout
# -------------------------

@app.get("/login", response_class=HTMLResponse)
def login_page(req: Request):

    return templates.TemplateResponse(
        request=req,
        name="login.html",
        context={
            "error": ""
        }
    )


@app.post("/login")
def login(
    req: Request,
    username: str = Form(...),
    password: str = Form(...)
):

    with SessionLocal() as db:

        user = (
            db.query(AdminUser)
            .filter_by(username=username)
            .first()
        )

        if user and verify_password(
            password,
            user.password_hash
        ):
            req.session["admin"] = True
            return RedirectResponse("/", 303)

    return templates.TemplateResponse(
        request=req,
        name="login.html",
        context={
            "error": "نام کاربری یا رمز عبور نادرست است."
        },
        status_code=401
    )


@app.get("/logout")
def logout(req: Request):

    req.session.clear()

    return RedirectResponse("/login", 303)


# -------------------------
# Products
# -------------------------

@app.get("/products", response_class=HTMLResponse)
def products(req: Request):

    if not auth(req):
        return RedirectResponse("/login", 303)

    with SessionLocal() as db:

        rows = (
            db.query(Product)
            .order_by(Product.id.desc())
            .all()
        )

    return templates.TemplateResponse(
        request=req,
        name="products.html",
        context={
            "rows": rows
        }
    )


@app.get("/products/edit/{pid}", response_class=HTMLResponse)
def edit_product(req: Request, pid: int):

    if not auth(req):
        return RedirectResponse("/login", 303)

    with SessionLocal() as db:

        rows = (
            db.query(Product)
            .order_by(Product.id.desc())
            .all()
        )

        edit = db.get(Product, pid)

    if not edit:
        return RedirectResponse("/products", 303)

    return templates.TemplateResponse(
        request=req,
        name="products.html",
        context={
            "rows": rows,
            "edit": edit
        }
    )


@app.post("/products/save")
async def save_product(
    req: Request,
    id: int = Form(0),
    name: str = Form(...),
    category: str = Form(...),
    description: str = Form(""),
    price: int = Form(...),
    stock: int = Form(0),
    image_url: str = Form(""),
    image: UploadFile | None = File(None)
):

    if not auth(req):
        return RedirectResponse("/login", 303)

    if price < 0 or stock < 0 or not name.strip():
        return RedirectResponse("/products", 303)

    with SessionLocal() as db:

        p = db.get(Product, id) if id else Product()

        p.name = name.strip()
        p.category = category.strip()
        p.description = description
        p.price = price
        p.stock = stock

        if image and image.filename:

            ext = Path(image.filename).suffix.lower()

            if ext not in [".png", ".jpg", ".jpeg", ".webp"]:
                return RedirectResponse("/products", 303)

            filename = uuid.uuid4().hex + ext

            with (BASE / "uploads" / filename).open("wb") as out:
                shutil.copyfileobj(image.file, out)

            p.image_url = "/uploads/" + filename

        elif image_url:
            p.image_url = image_url

        db.add(p)
        db.commit()

    return RedirectResponse("/products", 303)


@app.post("/products/{pid}/delete")
def delete_product(req: Request, pid: int):

    if not auth(req):
        return RedirectResponse("/login", 303)

    with SessionLocal() as db:

        p = db.get(Product, pid)

        if p:
            db.delete(p)
            db.commit()

    return RedirectResponse("/products", 303)


@app.post("/products/{pid}/toggle")
def toggle_product(req: Request, pid: int):

    if not auth(req):
        return RedirectResponse("/login", 303)

    with SessionLocal() as db:

        p = db.get(Product, pid)

        if p:
            p.active = not p.active
            db.commit()

    return RedirectResponse("/products", 303)


# -------------------------
# Orders
# -------------------------

@app.get("/orders", response_class=HTMLResponse)
def orders(req: Request, deleted: int | None = None):

    if not auth(req):
        return RedirectResponse("/login", 303)

    with SessionLocal() as db:

        rows = (
            db.query(Order)
            .order_by(Order.id.desc())
            .all()
        )

    return templates.TemplateResponse(
        request=req,
        name="orders.html",
        context={
            "rows": rows,
            "deleted": deleted
        }
    )


# -------------------------
# Delete Selected Demo Orders
# -------------------------

@app.post("/orders/delete-selected")
def delete_selected_demo_orders(
    req: Request,
    selected_ids: list[int] = Form(default=[])
):

    if not auth(req):
        return RedirectResponse("/login", 303)

    if not selected_ids:
        return RedirectResponse("/orders", 303)

    with SessionLocal() as db:

        demo_orders = (
            db.query(Order)
            .filter(
                Order.id.in_(selected_ids),
                Order.demo.is_(True)
            )
            .all()
        )

        deleted_count = len(demo_orders)

        for order in demo_orders:
            db.delete(order)

        db.commit()

    return RedirectResponse(
        f"/orders?deleted={deleted_count}",
        303
    )


# -------------------------
# Update Order Status
# -------------------------

@app.post("/orders/{oid}/status")
def status(
    req: Request,
    oid: int,
    status: str = Form(...)
):

    if not auth(req):
        return RedirectResponse("/login", 303)

    allowed = [
        "ثبت‌شده",
        "در حال آماده‌سازی",
        "آماده تحویل",
        "ارسال‌شده",
        "تکمیل‌شده",
        "لغوشده",
        "ردشده"
    ]

    if status not in allowed:
        return RedirectResponse("/orders", 303)

    with SessionLocal() as db:

        o = db.get(Order, oid)

        if o:
            o.status = status
            db.commit()

    return RedirectResponse("/orders", 303)
