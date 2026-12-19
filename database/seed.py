from database.db import Base,engine,SessionLocal
from models.models import Product, AdminUser
from services.security import hash_password
from config.settings import settings
ITEMS=[["تی‌شرت مینیمال", "پوشاک", "تی‌شرت نخی با برش آزاد و دوخت باکیفیت.", 590000, "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=800"], ["هودی روزمره", "پوشاک", "هودی گرم مناسب استفاده روزانه.", 1250000, "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=800"], ["پیراهن لینن", "پوشاک", "پیراهن سبک لینن برای استایل تابستانی.", 1480000, "https://images.unsplash.com/photo-1596755389378-c31d21fd1273?w=800"], ["شلوار جین کلاسیک", "پوشاک", "جین خوش‌فرم با پارچه مقاوم.", 1690000, "https://images.unsplash.com/photo-1542272604-787c3835535d?w=800"], ["مانتو کژوال", "پوشاک", "مانتو ساده و کاربردی با فرم آزاد.", 2190000, "https://images.unsplash.com/photo-1539109136881-3be0616acf4b?w=800"], ["کتانی سفید", "کفش", "کتانی سبک با کفی نرم.", 2350000, "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800"], ["بوت شهری", "کفش", "بوت روزمره با طراحی مینیمال.", 2890000, "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=800"], ["صندل راحتی", "کفش", "صندل سبک مناسب روزهای گرم.", 980000, "https://images.unsplash.com/photo-1562273138-f46be4ebdf33?w=800"], ["کیف دوشی", "اکسسوری", "کیف جمع‌وجور برای استفاده روزانه.", 1150000, "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?w=800"], ["کوله مینیمال", "اکسسوری", "کوله سبک با فضای کافی.", 1450000, "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=800"], ["عینک آفتابی", "اکسسوری", "فریم سبک با طراحی کلاسیک.", 890000, "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=800"], ["ساعت روزمره", "اکسسوری", "ساعت مینیمال مناسب استایل روزانه.", 1850000, "https://images.unsplash.com/photo-1524805444758-089113d48a6d?w=800"], ["کلاه کپ", "اکسسوری", "کلاه سبک با بند قابل تنظیم.", 420000, "https://images.unsplash.com/photo-1588850561407-ed78c282e89b?w=800"], ["شال بافت", "اکسسوری", "شال نرم و گرم با بافت لطیف.", 650000, "https://images.unsplash.com/photo-1601924994987-69e26d50dc26?w=800"], ["کمربند چرمی", "اکسسوری", "کمربند ساده با سگک فلزی.", 760000, "https://images.unsplash.com/photo-1624222247344-550fb8d5f7c0?w=800"]]
def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(AdminUser).filter_by(username=settings.ADMIN_USERNAME).first() is None:
            db.add(AdminUser(username=settings.ADMIN_USERNAME,password_hash=hash_password(settings.ADMIN_PASSWORD)))
            db.commit()
        if db.query(Product).count()==0:
            for name,cat,desc,price,img in ITEMS:
                db.add(Product(name=name,category=cat,description=desc,price=price,stock=20,image_url=img,active=True))
            db.commit()
if __name__=='__main__': seed(); print('پایگاه داده و محصولات نمونه آماده شد.')
