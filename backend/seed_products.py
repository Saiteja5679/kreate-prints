import json
from pathlib import Path
from sqlalchemy import select
from app.database import Base, engine, SessionLocal
from app.models import Product

Base.metadata.create_all(bind=engine)
items=json.loads(Path("seed_products.json").read_text(encoding="utf-8"))
with SessionLocal() as db:
    for item in items:
        existing=db.scalar(select(Product).where(Product.sku==item["sku"]))
        if existing is None:
            
            if item.get("category") in {"clothing", "winterwear"}:
                item["variants"] = {"sizes": ["S", "M", "L", "XL", "XXL"], "colours": ["Black", "White", "Red"], "print_placements": ["Front", "Back", "Both"]}
            db.add(Product(**item))
    db.commit()
print(f"Seeded {len(items)} catalog products (existing SKUs left unchanged).")
