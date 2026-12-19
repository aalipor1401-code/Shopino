from database.db import SessionLocal
from models.models import Product

images = {
    1: "https://my.uploadkon.ir/d/p38YBhJZSmf8SnneoCnKvxI5Sr1ot1/MTc0NzczfHBhZA.jpg",
    2: "https://my.uploadkon.ir/d/WmxgxMwDcaO22F0cu18Vy4pmXnM0sT/MTc0NzY1fHBhZA.jpg",
    3: "https://my.uploadkon.ir/d/zh9d1kdbCzMqpUqrRARemW8u2yGoFr/MTc0NzY2fHBhZA.jpg",
    4: "https://my.uploadkon.ir/d/Cb2bfGoW2MRpSUlxpZJRlISYAFps3D/MTc0NzY3fHBhZA.jpg",
    5: "https://my.uploadkon.ir/d/4khwxYKeFFxhDvQ4W0Vvq13zgZNA69/MTc0NzY4fHBhZA.jpg",
    6: "https://my.uploadkon.ir/d/6gjbKjFMxlFeTQw0rPHeenA286bfp5/MTc0NzY5fHBhZA.jpg",
    7: "https://my.uploadkon.ir/d/YiBBCwh6lV76GrJAVu2ur05Qmk4GIe/MTc0NzY0fHBhZA.jpg",
    8: "https://my.uploadkon.ir/d/7jJn9gxaH3QqbizRYf0IVUXoHMfxfL/MTc0NzcwfHBhZA.jpg",
    9: "https://my.uploadkon.ir/d/PLAwJignci9SLIB4qQDVBAVGBeuYu0/MTc0NzcxfHBhZA.jpg",
    10: "https://my.uploadkon.ir/d/DXkPMFl7J7iDnaU66x2L74OtUbjpbD/MTc0NzcyfHBhZA.jpg",
    11: "https://my.uploadkon.ir/d/ixUEY5b6Re2kcltPdK576B7lyC0cCR/MTc0Nzg4fHBhZA.jpg",
    12: "https://my.uploadkon.ir/d/86ycBrjrhKLaBvYzxUA72eNjNG9xOd/MTc0Nzg5fHBhZA.jpg",
    13: "https://my.uploadkon.ir/d/PSzbTP6MtEfRiHvg8cwnc9At31Ne91/MTc0NzkwfHBhZA.jpg",
    14: "https://my.uploadkon.ir/d/nSOhRxezzmMbIdtfAUBabgO0VwK759/MTc0NzkxfHBhZA.jpg",
    15: "https://my.uploadkon.ir/d/Nwgv3LC14kZJW7twQm8Bdu7rMJ3ZJX/MTc0NzkyfHBhZA.jpg",
}

db = SessionLocal()

try:
    products = db.query(Product).order_by(Product.id).all()

    if len(products) != 15:
        raise Exception(f"تعداد محصولات ۱۵ نیست؛ تعداد فعلی: {len(products)}")

    for product in products:
        product.image_url = images[product.id]

    db.commit()

    print("تصاویر با موفقیت به‌روزرسانی شدند:")
    for product in products:
        print(product.id, "|", product.name, "|", product.image_url)

except Exception as error:
    db.rollback()
    print("خطا:", error)

finally:
    db.close()
