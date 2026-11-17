import os, uuid, json, secrets
from decimal import Decimal
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select
from .config import settings
from .database import Base, engine, get_db
from . import models, schemas

app = FastAPI(title="Kreate Prints API", version="1.0.0", description="Products, customer orders and WhatsApp handoff for Kreate Prints")
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_credentials=True, allow_methods=["GET","POST","PATCH","OPTIONS"], allow_headers=["*"])
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")
Base.metadata.create_all(bind=engine)

def admin_guard(x_admin_key: str | None = Header(default=None)):
    if not settings.admin_api_key or settings.admin_api_key == "change-me" or not secrets.compare_digest(x_admin_key or "", settings.admin_api_key):
        raise HTTPException(status_code=401, detail="Valid admin API key required")

@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        db.execute(select(1))
        return {"status":"ok", "database":"connected", "service":"kreate-prints-api"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database connection failed") from exc

@app.get("/api/products", response_model=list[schemas.ProductOut])
def list_products(category: str | None = None, search: str | None = None, db: Session = Depends(get_db)):
    stmt = select(models.Product).where(models.Product.active.is_(True)).order_by(models.Product.category, models.Product.name)
    if category: stmt = stmt.where(models.Product.category == category)
    if search: stmt = stmt.where(models.Product.name.ilike(f"%{search}%"))
    return db.scalars(stmt).all()

@app.post("/api/orders", status_code=201)
def create_order(payload: schemas.OrderCreate, db: Session = Depends(get_db)):
    phone = ''.join(ch for ch in payload.phone if ch.isdigit())
    if len(phone) < 10:
        raise HTTPException(422, "Enter a valid phone number")
    skus = {item.product_sku for item in payload.items if item.product_sku}
    ids = {item.product_id for item in payload.items if item.product_id is not None}
    stmt = select(models.Product).where(models.Product.active.is_(True))
    if skus or ids:
        stmt = stmt.where((models.Product.sku.in_(skus) if skus else models.Product.id.in_([-1])) | (models.Product.id.in_(ids) if ids else models.Product.id.in_([-1])))
    products = db.scalars(stmt).all()
    by_sku = {p.sku: p for p in products}
    by_id = {p.id: p for p in products}
    resolved = []
    for item in payload.items:
        product = by_sku.get(item.product_sku) if item.product_sku else by_id.get(item.product_id)
        if product is None:
            raise HTTPException(400, f"Product unavailable: {item.product_sku or item.product_id}")
        base = Decimal(str(product.price)) * item.quantity
        line_total = Decimal(str(item.requested_total)) if item.requested_total is not None else base
        resolved.append((item, product, line_total))
    subtotal = sum((line for _, _, line in resolved), Decimal("0.00"))
    customer = db.scalar(select(models.Customer).where(models.Customer.phone == phone))
    if customer is None:
        customer = models.Customer(name=payload.customer_name.strip(), phone=phone, email=payload.email)
        db.add(customer); db.flush()
    else:
        customer.name = payload.customer_name.strip(); customer.email = payload.email or customer.email
    discount = min(Decimal(str(payload.discount_amount)), subtotal)
    final_estimate = subtotal - discount
    order_no = "KP-" + uuid.uuid4().hex[:10].upper()
    order = models.Order(order_number=order_no, customer_id=customer.id, subtotal=subtotal, total=final_estimate, address=payload.address, city=payload.city, pincode=payload.pincode, notes=payload.notes)
    db.add(order); db.flush()
    for item, product, line_total in resolved:
        customization = json.dumps(item.customization, ensure_ascii=False) if item.customization else None
        unit_price = (line_total / item.quantity).quantize(Decimal("0.01"))
        order.items.append(models.OrderItem(product_id=product.id, product_name=item.product_name or product.name, sku=product.sku, quantity=item.quantity, unit_price=unit_price, line_total=line_total, customization=customization, design_url=item.design_url))
    db.commit()
    lines = [f"Hello Kreate Prints! I placed an order.", f"Order: {order_no}", f"Customer: {customer.name}", f"Phone: {customer.phone}"]
    for idx, it in enumerate(order.items, 1):
        lines.append(f"{idx}. {it.product_name} x {it.quantity} - Rs.{it.line_total}")
        if it.customization: lines.append("   Customization: " + it.customization)
        if it.design_url: lines.append("   Design: " + it.design_url)
    if discount > 0: lines.append(f"Requested promotion/discount: Rs.{discount}")
    lines += [f"Estimated total: Rs.{order.total}", f"Address: {payload.address or '-'}, {payload.city or '-'} - {payload.pincode or '-'}", "Please confirm the final quote and share payment details."]
    wa = f"https://wa.me/{settings.whatsapp_number}?text=" + __import__('urllib.parse').parse.quote("\n".join(lines)) if settings.whatsapp_number else None
    return {"order_number": order_no, "status": order.status, "subtotal": float(subtotal), "total": float(final_estimate), "whatsapp_url": wa, "message": "Order saved. Continue to WhatsApp to confirm. Prices are estimates until confirmed by Kreate Prints."}

@app.post("/api/uploads/design", status_code=201)
async def upload_design(file: UploadFile = File(...)):
    allowed={"image/png","image/jpeg","image/webp"}
    if file.content_type not in allowed: raise HTTPException(415,"Upload PNG, JPG or WEBP artwork")
    content=await file.read(settings.max_upload_mb*1024*1024+1)
    if len(content)>settings.max_upload_mb*1024*1024: raise HTTPException(413,"File exceeds upload limit")
    ext={"image/png":".png","image/jpeg":".jpg","image/webp":".webp"}[file.content_type]
    name=uuid.uuid4().hex+ext; path=Path(settings.upload_dir)/name; path.write_bytes(content)
    return {"url":f"/uploads/{name}","filename":name,"size":len(content)}

@app.get("/api/admin/orders", dependencies=[Depends(admin_guard)])
def admin_orders(db: Session = Depends(get_db)):
    rows=db.scalars(select(models.Order).options(joinedload(models.Order.customer), joinedload(models.Order.items)).order_by(models.Order.created_at.desc())).unique().all()
    return [{"order_number":o.order_number,"status":o.status,"customer":{"name":o.customer.name,"phone":o.customer.phone,"email":o.customer.email},"total":float(o.total),"created_at":o.created_at.isoformat(),"items":[{"name":i.product_name,"sku":i.sku,"quantity":i.quantity,"line_total":float(i.line_total),"customization":i.customization,"design_url":i.design_url} for i in o.items]} for o in rows]

@app.patch("/api/admin/orders/{order_number}", dependencies=[Depends(admin_guard)])
def update_order(order_number: str, payload: schemas.OrderStatusUpdate, db: Session = Depends(get_db)):
    order=db.scalar(select(models.Order).where(models.Order.order_number==order_number))
    if not order: raise HTTPException(404,"Order not found")
    order.status=payload.status; db.commit()
    return {"order_number":order.order_number,"status":order.status}

@app.post("/api/admin/products", dependencies=[Depends(admin_guard)], status_code=201)
def create_product(payload: dict, db: Session = Depends(get_db)):
    required={"sku","name","category","price"}
    if not required.issubset(payload): raise HTTPException(422,"sku, name, category and price are required")
    if db.scalar(select(models.Product).where(models.Product.sku==payload["sku"])): raise HTTPException(409,"SKU already exists")
    p=models.Product(sku=payload["sku"],name=payload["name"],category=payload["category"],description=payload.get("description",""),price=payload["price"],image_url=payload.get("image_url"),active=payload.get("active",True))
    db.add(p); db.commit(); db.refresh(p); return schemas.ProductOut.model_validate(p)
