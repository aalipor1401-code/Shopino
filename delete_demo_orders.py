
from database.db import SessionLocal
from models.models import Order

def delete_demo_orders():
    with SessionLocal() as db:
        demo_orders = (
            db.query(Order)
            .filter(Order.demo.is_(True))
            .all()
        )

        order_count = len(demo_orders)
        item_count = sum(len(order.items) for order in demo_orders)

        if order_count == 0:
            print("هیچ سفارش آزمایشی برای حذف وجود ندارد.")
            return

        print(f"تعداد سفارش‌های آزمایشی: {order_count}")
        print(f"تعداد اقلام سفارش‌ها: {item_count}")

        confirm = input(
            "آیا از حذف این سفارش‌ها مطمئن هستید؟ (yes/no): "
        )

        if confirm.strip().lower() == "yes":
            for order in demo_orders:
                db.delete(order)

            db.commit()

            print("سفارش‌های آزمایشی با موفقیت حذف شدند.")
            print("محصولات و تصاویر فروشگاه دست‌نخورده باقی ماندند.")
        else:
            print("عملیات حذف لغو شد.")

if __name__ == "__main__":
    delete_demo_orders()
