import secrets,string
from models.models import Order,OrderItem,Product
def create_order(db,telegram_id,name,phone,address,notes,cart,order_type='',payment='دمو',fee=0):
    total=0; rows=[]
    for pid,qty in cart.items():
        p=db.get(Product,int(pid))
        if not p or not p.active or qty<1 or qty>50 or p.stock<qty: raise ValueError('موجودی یا اطلاعات یکی از محصولات کافی نیست.')
        total+=p.price*qty; rows.append((p,qty))
    total+=fee
    code='DM-'+''.join(secrets.choice(string.ascii_uppercase+string.digits) for _ in range(7))
    order=Order(tracking_code=code,telegram_id=str(telegram_id),customer_name=name,phone=phone,address=address,notes=notes,order_type=order_type,payment_method=payment,total=total,status='ثبت‌شده',demo=True)
    for p,q in rows:
        order.items.append(OrderItem(product_name=p.name,quantity=q,unit_price=p.price))
        p.stock-=q
    db.add(order); db.commit(); return order
