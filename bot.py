
import asyncio
import logging
import re

from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile,
    BotCommand,
    MenuButtonCommands
)
from aiogram.fsm.storage.memory import MemoryStorage

from database.db import SessionLocal
from database.seed import seed
from models.models import Product, Order
from services.orders import create_order
from config.settings import settings


# =====================================================
# تنظیمات لاگ
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    filename='bot.log',
    format='%(asctime)s %(levelname)s %(message)s'
)

dp = Dispatcher(storage=MemoryStorage())

# سبد خرید کاربران
cart = {}

# کاربرانی که وارد مرحله ثبت سفارش شده‌اند
pending_checkout = set()


# =====================================================
# توابع عمومی
# =====================================================

def kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


def money(n):
    return f"{n:,} تومان"


def order_format_help():
    return (
        "⚠️ قالب اطلاعات شما صحیح نیست.\n\n"
        "لطفاً اطلاعات را دقیقاً در سه بخش ارسال کنید:\n\n"
        "نام و نام خانوادگی | شماره تماس | آدرس\n\n"
        "مثال با خط عمودی:\n"
        "علی رضایی | 09120000000 | تهران، خیابان نمونه\n\n"
        "مثال با خط تیره:\n"
        "علی رضایی - 09120000000 - تهران، خیابان نمونه\n\n"
        "لطفاً بین بخش‌ها از جداکننده استفاده کنید."
    )


# =====================================================
# صفحه اصلی ربات
# =====================================================

def main_menu_keyboard():
    return kb([
        [
            InlineKeyboardButton(
                text='🛍 مشاهده محصولات',
                callback_data='catalog'
            )
        ],
        [
            InlineKeyboardButton(
                text='🧺 سبد خرید',
                callback_data='cart'
            ),
            InlineKeyboardButton(
                text='📦 سفارش‌های من',
                callback_data='orders'
            )
        ],
        [
            InlineKeyboardButton(
                text='✨ امکانات ربات',
                callback_data='features'
            )
        ],
        [
            InlineKeyboardButton(
                text='☎️ پشتیبانی',
                callback_data='support'
            )
        ]
    ])


def main_menu_text(first_name):
    return (
        f"سلام {first_name} عزیز 🌿\n"
        f"به {settings.BRAND_NAME} خوش آمدی.\n\n"
        "از منوی زیر می‌توانی محصولات را مشاهده کنی، "
        "سفارش آزمایشی ثبت کنی یا با امکانات فروشگاه آشنا شوی.\n\n"
        "💡 این ربات یک نسخه نمایشی از فروشگاه آنلاین است."
    )


# =====================================================
# شروع ربات
# =====================================================

@dp.message(CommandStart())
async def start(m: Message):

    await m.answer(
        main_menu_text(m.from_user.first_name),
        reply_markup=main_menu_keyboard()
    )


# =====================================================
# معرفی امکانات ربات
# =====================================================

@dp.callback_query(F.data == 'features')
async def features(c: CallbackQuery):

    text = (
        "✨ **امکانات ربات فروشگاهی Shopino**\n\n"

        "🛍 **۱. فروشگاه آنلاین**\n"
        "• نمایش محصولات همراه تصاویر\n"
        "• دسته‌بندی محصولات\n"
        "• نمایش قیمت و موجودی کالا\n\n"

        "🧺 **۲. سیستم خرید و سبد خرید**\n"
        "• افزودن محصولات به سبد خرید\n"
        "• افزایش و کاهش تعداد کالاها\n"
        "• مشاهده مبلغ نهایی خرید\n"
        "• ثبت سفارش مشتری\n\n"

        "📦 **۳. مدیریت سفارش مشتری**\n"
        "• دریافت نام و نام خانوادگی\n"
        "• دریافت شماره تماس و آدرس\n"
        "• تولید کد پیگیری اختصاصی\n"
        "• مشاهده سفارش‌های قبلی\n\n"

        "⚙️ **۴. پنل مدیریت اختصاصی**\n"
        "• مشاهده داشبورد فروش\n"
        "• افزودن و ویرایش محصولات\n"
        "• مدیریت قیمت و موجودی\n"
        "• مشاهده سفارش‌های مشتریان\n"
        "• تغییر وضعیت سفارش‌ها\n\n"

        "🚀 **۵. قابلیت توسعه و شخصی‌سازی**\n"
        "امکان طراحی امکانات اختصاصی متناسب با "
        "نوع فعالیت و نیاز کسب‌وکار شما وجود دارد.\n\n"

        "💡 **توجه:** این نسخه صرفاً نمونه نمایشی است. "
        "پرداخت واقعی در آن فعال نیست و امکانات آن "
        "قابل توسعه و سفارشی‌سازی هستند."
    )

    await c.message.answer(
        text,
        parse_mode='Markdown',
        reply_markup=kb([
            [
                InlineKeyboardButton(
                    text='🛍 مشاهده محصولات',
                    callback_data='catalog'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🏠 بازگشت به منوی اصلی',
                    callback_data='home'
                )
            ]
        ])
    )

    await c.answer()


# =====================================================
# راهنما
# =====================================================

@dp.message(Command('help'))
async def help_cmd(m: Message):

    await m.answer(
        "📖 راهنمای استفاده از Shopino\n\n"
        "/start - نمایش منوی اصلی\n"
        "/catalog - مشاهده محصولات\n"
        "/cart - مشاهده سبد خرید\n"
        "/orders - سفارش‌های من\n"
        "/help - راهنما\n\n"
        "برای آشنایی با قابلیت‌های فروشگاه، "
        "گزینه «✨ امکانات ربات» را در منوی اصلی انتخاب کنید.",
        reply_markup=main_menu_keyboard()
    )


# =====================================================
# نمایش دسته‌بندی‌ها
# =====================================================

@dp.callback_query(F.data == 'catalog')
async def catalog(c: CallbackQuery):

    with SessionLocal() as db:
        cats = [
            x[0]
            for x in db.query(Product.category)
            .filter(Product.active == True)
            .distinct()
            .all()
        ]

    if not cats:
        await c.message.answer(
            'در حال حاضر محصولی برای نمایش وجود ندارد.'
        )
        await c.answer()
        return

    await c.message.answer(
        '🛍 دسته‌بندی موردنظر را انتخاب کنید:',
        reply_markup=kb(
            [
                [
                    InlineKeyboardButton(
                        text=x,
                        callback_data='cat:' + x
                    )
                ]
                for x in cats
            ] + [
                [
                    InlineKeyboardButton(
                        text='🏠 بازگشت به منو',
                        callback_data='home'
                    )
                ]
            ]
        )
    )

    await c.answer()


# =====================================================
# نمایش محصولات یک دسته‌بندی
# =====================================================

@dp.callback_query(F.data.startswith('cat:'))
async def category(c: CallbackQuery):

    cat = c.data[4:]

    with SessionLocal() as db:

        ps = (
            db.query(Product)
            .filter_by(category=cat, active=True)
            .all()
        )

        for p in ps:

            caption = (
                f'**{p.name}**\n'
                f'{p.description}\n'
                f'قیمت: {money(p.price)}\n'
                f'موجودی: {p.stock}'
            )

            markup = kb([
                [
                    InlineKeyboardButton(
                        text='➕ افزودن به سبد',
                        callback_data=f'add:{p.id}'
                    )
                ]
            ])

            try:

                if p.image_url and p.image_url.startswith('/uploads/'):

                    local_file = (
                        Path(__file__).parent
                        / 'uploads'
                        / Path(p.image_url).name
                    )

                    await c.message.answer_photo(
                        FSInputFile(local_file),
                        caption=caption,
                        parse_mode='Markdown',
                        reply_markup=markup
                    )

                elif p.image_url and (
                    p.image_url.startswith('https://')
                    or p.image_url.startswith('http://')
                ):

                    await c.message.answer_photo(
                        p.image_url,
                        caption=caption,
                        parse_mode='Markdown',
                        reply_markup=markup
                    )

                else:

                    await c.message.answer(
                        caption,
                        parse_mode='Markdown',
                        reply_markup=markup
                    )

            except Exception:

                logging.exception(
                    'خطا در نمایش تصویر محصول'
                )

                await c.message.answer(
                    caption,
                    parse_mode='Markdown',
                    reply_markup=markup
                )

    await c.answer()


# =====================================================
# دستور مشاهده محصولات
# =====================================================

@dp.message(Command('catalog'))
async def catalog_command(m: Message):

    with SessionLocal() as db:

        cats = [
            x[0]
            for x in db.query(Product.category)
            .filter(Product.active == True)
            .distinct()
            .all()
        ]

    if not cats:

        await m.answer(
            'در حال حاضر محصولی برای نمایش وجود ندارد.'
        )
        return

    await m.answer(
        '🛍 دسته‌بندی موردنظر را انتخاب کنید:',
        reply_markup=kb([
            [
                InlineKeyboardButton(
                    text=x,
                    callback_data='cat:' + x
                )
            ]
            for x in cats
        ])
    )


# =====================================================
# افزودن محصول به سبد خرید
# =====================================================

@dp.callback_query(F.data.startswith('add:'))
async def add(c: CallbackQuery):

    pid = int(c.data.split(':')[1])

    cart.setdefault(c.from_user.id, {})

    cart[c.from_user.id][pid] = (
        cart[c.from_user.id].get(pid, 0) + 1
    )

    await c.answer(
        'به سبد خرید اضافه شد.',
        show_alert=True
    )


# =====================================================
# نمایش سبد خرید
# =====================================================

@dp.callback_query(F.data == 'cart')
async def show_cart(c: CallbackQuery):

    items = cart.get(c.from_user.id, {})

    if not items:

        await c.message.answer(
            '🧺 سبد خرید شما خالی است.'
        )

        await c.answer()
        return

    lines = []
    total = 0

    with SessionLocal() as db:

        for pid, q in items.items():

            p = db.get(Product, pid)

            if p:

                lines.append(
                    f'{p.name} × {q} = {money(p.price * q)}'
                )

                total += p.price * q

    if not lines:

        await c.message.answer(
            'سبد خرید شما خالی است.'
        )

        await c.answer()
        return

    await c.message.answer(
        '🧺 سبد خرید\n'
        + '\n'.join(lines)
        + f'\n\nجمع کل: {money(total)}',

        reply_markup=kb([
            [
                InlineKeyboardButton(
                    text='➖ یک عدد از آخرین کالا',
                    callback_data='minus'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🧾 ثبت سفارش آزمایشی',
                    callback_data='checkout'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🗑 خالی کردن سبد',
                    callback_data='clear'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🏠 منوی اصلی',
                    callback_data='home'
                )
            ]
        ])
    )

    await c.answer()


# =====================================================
# دستور نمایش سبد خرید
# =====================================================

@dp.message(Command('cart'))
async def cart_command(m: Message):

    items = cart.get(m.from_user.id, {})

    if not items:

        await m.answer(
            '🧺 سبد خرید شما خالی است.'
        )
        return

    lines = []
    total = 0

    with SessionLocal() as db:

        for pid, q in items.items():

            p = db.get(Product, pid)

            if p:

                lines.append(
                    f'{p.name} × {q} = {money(p.price * q)}'
                )

                total += p.price * q

    if not lines:

        await m.answer(
            'سبد خرید شما خالی است.'
        )
        return

    await m.answer(
        '🧺 سبد خرید شما:\n'
        + '\n'.join(lines)
        + f'\n\nجمع کل: {money(total)}',

        reply_markup=kb([
            [
                InlineKeyboardButton(
                    text='➖ یک عدد از آخرین کالا',
                    callback_data='minus'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🧾 ثبت سفارش آزمایشی',
                    callback_data='checkout'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🗑 خالی کردن سبد',
                    callback_data='clear'
                )
            ],
            [
                InlineKeyboardButton(
                    text='🏠 منوی اصلی',
                    callback_data='home'
                )
            ]
        ])
    )


# =====================================================
# کم کردن تعداد محصول
# =====================================================

@dp.callback_query(F.data == 'minus')
async def minus(c: CallbackQuery):

    items = cart.get(c.from_user.id, {})

    if items:

        pid = list(items)[-1]

        items[pid] -= 1

        if items[pid] <= 0:
            del items[pid]

    await c.answer(
        'سبد به‌روزرسانی شد.'
    )

    await show_cart(c)


# =====================================================
# خالی کردن سبد خرید
# =====================================================

@dp.callback_query(F.data == 'clear')
async def clear(c: CallbackQuery):

    cart[c.from_user.id] = {}

    pending_checkout.discard(c.from_user.id)

    await c.answer(
        'سبد خالی شد.'
    )

    await c.message.answer(
        'سبد خرید شما خالی شد.'
    )


# =====================================================
# شروع فرایند ثبت سفارش
# =====================================================

@dp.callback_query(F.data == 'checkout')
async def checkout(c: CallbackQuery):

    if not cart.get(c.from_user.id):

        await c.answer(
            'سبد خالی است.',
            show_alert=True
        )
        return

    pending_checkout.add(c.from_user.id)

    await c.message.answer(
        'برای ثبت سفارش آزمایشی، اطلاعات را در یک پیام با این قالب بفرستید:\n\n'
        'نام و نام خانوادگی | شماره تماس | آدرس\n\n'
        'مثال:\n'
        'علی رضایی | 09120000000 | تهران، خیابان نمونه\n\n'
        'یا با خط تیره:\n'
        'علی رضایی - 09120000000 - تهران، خیابان نمونه\n\n'
        'اگر قالب را اشتباه وارد کنید، ربات به شما هشدار می‌دهد.\n'
        'این اطلاعات فقط برای تست است.'
    )

    await c.answer()


# =====================================================
# دستور نمایش سفارش‌های مشتری
# =====================================================

@dp.message(Command('orders'))
async def orders_command(m: Message):

    with SessionLocal() as db:

        user_orders = (
            db.query(Order)
            .filter_by(telegram_id=str(m.from_user.id))
            .order_by(Order.id.desc())
            .limit(10)
            .all()
        )

        result = '\n'.join([
            f'{o.tracking_code} | {o.status} | {money(o.total)}'
            for o in user_orders
        ])

    await m.answer(
        '📦 سفارش‌های اخیر شما:\n\n' + result
        if result
        else 'هنوز سفارشی ثبت نکرده‌اید.'
    )


# =====================================================
# دریافت و بررسی اطلاعات مشتری
# =====================================================

@dp.message(F.text)
async def receive_order(m: Message):

    user_id = m.from_user.id

    if user_id not in pending_checkout:
        return

    if not m.text:
        return

    text = m.text.strip()

    separator_pattern = (
        r'\s*(?:\||\s+-\s+|\s+–\s+|\s+—\s+)\s*'
    )

    parts = re.split(
        separator_pattern,
        text,
        maxsplit=2
    )

    if len(parts) != 3:

        await m.answer(
            order_format_help()
        )
        return

    name, phone, address = [
        part.strip()
        for part in parts
    ]

    if not name or not phone or not address:

        await m.answer(
            order_format_help()
        )
        return

    phone_digits = re.sub(
        r'\D',
        '',
        phone
    )

    if len(phone_digits) < 10:

        await m.answer(
            '⚠️ شماره تماس واردشده معتبر نیست.\n'
            'لطفاً شماره تماس را دوباره بررسی و ارسال کنید.'
        )
        return

    items = cart.get(user_id, {})

    if not items:

        pending_checkout.discard(user_id)

        await m.answer(
            '⚠️ سبد خرید شما خالی است. ابتدا محصولی به سبد اضافه کنید.'
        )
        return

    try:

        with SessionLocal() as db:

            order = create_order(
                db,
                user_id,
                name,
                phone,
                address,
                'سفارش ثبت‌شده از ربات',
                items,
                order_type='فروش اینترنتی',
                fee=0
            )

            tracking_code = order.tracking_code
            order_total = order.total
            order_status = order.status

        cart[user_id] = {}

        pending_checkout.discard(user_id)

        await m.answer(
            f'✅ سفارش آزمایشی شما با موفقیت ثبت شد.\n\n'
            f'کد پیگیری: **{tracking_code}**\n'
            f'مبلغ: {money(order_total)}\n'
            f'وضعیت: {order_status}',
            parse_mode='Markdown',
            reply_markup=main_menu_keyboard()
        )

    except ValueError as e:

        await m.answer(str(e))

    except Exception:

        logging.exception(
            'خطا در ثبت سفارش'
        )

        await m.answer(
            '❌ هنگام ثبت سفارش مشکلی پیش آمد.\n'
            'لطفاً دوباره تلاش کنید یا با پشتیبانی تماس بگیرید.'
        )


# =====================================================
# نمایش سفارش‌ها با دکمه
# =====================================================

@dp.callback_query(F.data == 'orders')
async def orders(c: CallbackQuery):

    with SessionLocal() as db:

        user_orders = (
            db.query(Order)
            .filter_by(telegram_id=str(c.from_user.id))
            .order_by(Order.id.desc())
            .limit(10)
            .all()
        )

        result = '\n'.join([
            f'{o.tracking_code} | {o.status} | {money(o.total)}'
            for o in user_orders
        ])

    await c.message.answer(
        '📦 سفارش‌های اخیر شما:\n\n'
        + result
        if result
        else 'هنوز سفارشی ثبت نکرده‌اید.',
        reply_markup=kb([
            [
                InlineKeyboardButton(
                    text='🏠 بازگشت به منوی اصلی',
                    callback_data='home'
                )
            ]
        ])
    )

    await c.answer()


# =====================================================
# پشتیبانی
# =====================================================

@dp.callback_query(F.data == 'support')
async def support(c: CallbackQuery):

    if settings.SUPPORT_USERNAME:

        text = (
            '☎️ پشتیبانی Shopino:\n'
            '@' + settings.SUPPORT_USERNAME
        )

    else:

        text = (
            '☎️ بخش پشتیبانی\n\n'
            'این بخش در نسخه نمایشی آماده اتصال '
            'به شناسه پشتیبانی کسب‌وکار شماست.'
        )

    await c.message.answer(
        text,
        reply_markup=kb([
            [
                InlineKeyboardButton(
                    text='🏠 بازگشت به منوی اصلی',
                    callback_data='home'
                )
            ]
        ])
    )

    await c.answer()


# =====================================================
# بازگشت به منوی اصلی
# =====================================================

@dp.callback_query(F.data == 'home')
async def home(c: CallbackQuery):

    await c.message.answer(
        main_menu_text(c.from_user.first_name),
        reply_markup=main_menu_keyboard()
    )

    await c.answer()


# =====================================================
# اجرای ربات
# =====================================================

async def main():

    seed()

    if (
        not settings.BOT_TOKEN
        or settings.BOT_TOKEN.startswith('PASTE_')
    ):

        raise RuntimeError(
            'توکن ربات تنظیم نشده است. فایل .env را تکمیل کنید.'
        )

    bot = Bot(settings.BOT_TOKEN)

    # ثبت دستورات منوی تلگرام
    try:

        await bot.set_my_commands([
            BotCommand(
                command="start",
                description="شروع و منوی اصلی"
            ),
            BotCommand(
                command="catalog",
                description="مشاهده محصولات"
            ),
            BotCommand(
                command="cart",
                description="سبد خرید"
            ),
            BotCommand(
                command="orders",
                description="سفارش‌های من"
            ),
            BotCommand(
                command="help",
                description="راهنما"
            )
        ])

        await bot.set_chat_menu_button(
            menu_button=MenuButtonCommands()
        )

        logging.info(
            "منوی دستورات تلگرام با موفقیت تنظیم شد."
        )

    except Exception:

        logging.exception(
            "تنظیم منوی تلگرام ناموفق بود؛ "
            "ربات به کار خود ادامه می‌دهد."
        )

    # شروع دریافت پیام‌ها
    try:

        await dp.start_polling(bot)

    finally:

        await bot.session.close()


if __name__ == '__main__':

    asyncio.run(main())
