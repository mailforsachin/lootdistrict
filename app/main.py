from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from app.database import engine

app = FastAPI(title="Loot District")

# Mount static files (CSS, images, etc.)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
def home():
    return """
    <h1>Loot District</h1>
    <p>Anime Collectibles * Blind Boxes * Sneaker Culture</p>
    <p>Store Coming Soon</p>
    """

@app.get("/products")
def products():
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT id, sku, name, price, inventory
                FROM products
            """)
        )
        result = []
        for row in rows:
            result.append({
                "id": row.id,
                "sku": row.sku,
                "name": row.name,
                "price": float(row.price),
                "inventory": row.inventory
            })
        return result

@app.get("/shop")
def shop(request: Request):
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT id, sku, name, slug, description, category,
                       price, inventory, image_url, active
                FROM products
                WHERE active = 1
            """)
        )
        products = []
        for row in rows:
            products.append({
                "id": row.id,
                "sku": row.sku,
                "name": row.name,
                "slug": row.slug,
                "description": row.description or "",
                "category": row.category or "",
                "price": float(row.price),
                "inventory": row.inventory,
                "image_url": row.image_url or "",
                "active": row.active
            })
    return templates.TemplateResponse(
        request=request,
        name="shop.html",
        context={"products": products}
    )

@app.get("/admin/products")
def admin_products(request: Request):
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT *
                FROM products
                ORDER BY id DESC
            """)
        )
        products = []
        for row in rows:
            products.append({
                "id": row.id,
                "sku": row.sku,
                "name": row.name,
                "slug": row.slug,
                "description": row.description or "",
                "category": row.category or "",
                "price": float(row.price),
                "inventory": row.inventory,
                "image_url": row.image_url or "",
                "active": row.active,
                "created_at": row.created_at,
                "updated_at": row.updated_at
            })
    return templates.TemplateResponse(
        request=request,
        name="admin_products.html",
        context={"products": products}
    )

@app.post("/admin/products")
def create_product(
    sku: str = Form(...),
    name: str = Form(...),
    slug: str = Form(...),
    description: str = Form(""),
    category: str = Form(""),
    price: float = Form(...),
    inventory: int = Form(0),
    image_url: str = Form("")
):
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO products
                (sku, name, slug, description, category, price, inventory, image_url)
                VALUES (:sku, :name, :slug, :description, :category, :price, :inventory, :image_url)
            """),
            {
                "sku": sku,
                "name": name,
                "slug": slug,
                "description": description,
                "category": category,
                "price": price,
                "inventory": inventory,
                "image_url": image_url
            }
        )
    return RedirectResponse(url="/admin/products", status_code=303)
