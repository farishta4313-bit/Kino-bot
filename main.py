import asyncio
import os
from aiohttp import web
import logging
from aiogram import Bot, Dispatcher, F, Router
from aiogram.enums import ChatMemberStatus, ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

# Logging (Loglarni ko'rish uchun)
logging.basicConfig(level=logging.INFO)

# ==============================================================================
# 🚨 MA'LUMOTLARINGIZ:
# ==============================================================================
BOT_TOKEN = "8031767864:AAGWr9w_VeCJzf_c-OHlvZ-NDvvdPqj3P-0"
ADMIN_ID = 8843053613

CARD_NUMBER = "4073 4200 5256 4964"
CARD_HOLDER = "Y.Sherifboyeva"

REQUIRED_CHANNEL = "@kino_va_multi_olam"
TELEGRAM_ADMIN = "https://t.me/y_sherifboyeva"
INSTAGRAM_URL = "https://instagram.com/kino_va_multi_olam"
YOUTUBE_URL = "https://youtube.com/@karimboyeva_y"
# ==============================================================================

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
router = Router()

USER_VIP_STATUS = {}

MOVIES_DATABASE = {
    "1001": {
        "title": "Aventchurlar",
        "type": "movie",
        "is_vip": False,
        "file_id": "BAACAgIAAxkBAAE...",
    },
    "2001": {
        "title": "Avatar 3",
        "type": "movie",
        "is_vip": True,
        "file_id": "BAACAgIAAxkBAAE...",
    },
    "3001": {
        "title": "Masha va Ayiq",
        "type": "cartoon",
        "is_vip": False,
        "file_id": "BAACAgIAAxkBAAE...",
    },
    "4001": {
        "title": "Mufasa: Qirol Sher",
        "type": "cartoon",
        "is_vip": True,
        "file_id": "BAACAgIAAxkBAAE...",
    },
}

# --- TUGMALAR (KEYBOARDS) ---

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="💎 Premium"), KeyboardButton(text="👤 Mening hisobim")],
        [
            KeyboardButton(text="ℹ️ Biz haqimizda"),
            KeyboardButton(text="✍️ Yordam va takliflar"),
        ],
    ],
    resize_keyboard=True,
)


def get_sub_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📢 Telegram kanal",
                    url=f"https://t.me/{REQUIRED_CHANNEL.replace('@', '')}",
                )
            ],
            [InlineKeyboardButton(text="📸 Instagram", url=INSTAGRAM_URL)],
            [InlineKeyboardButton(text="▶️ YouTube", url=YOUTUBE_URL)],
            [
                InlineKeyboardButton(
                    text="✅ Obunani tekshirish", callback_data="check_sub"
                )
            ],
        ]
    )


about_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📢 Telegram",
                url=f"https://t.me/{REQUIRED_CHANNEL.replace('@', '')}",
            )
        ],
        [InlineKeyboardButton(text="📸 Instagram", url=INSTAGRAM_URL)],
        [InlineKeyboardButton(text="▶️ YouTube", url=YOUTUBE_URL)],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_to_main_menu")],
    ]
)

help_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✍️ Adminga yozish", url=TELEGRAM_ADMIN)],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_to_main_menu")],
    ]
)

tariffs_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [
            InlineKeyboardButton(
                text="1 oylik Premium - 15 000 so'm", callback_data="buy_1_month"
            )
        ],
        [
            InlineKeyboardButton(
                text="12 oylik Premium - 50 000 so'm",
                callback_data="buy_12_month",
            )
        ],
        [
            InlineKeyboardButton(
                text="1 oylik VIP Tarif - 25 000 so'm", callback_data="buy_vip"
            )
        ],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_to_main_menu")],
    ]
)

back_to_tariffs_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="back_to_tariffs")]
    ]
)

vip_only_keyboard = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="💎 VIP Tarif", callback_data="buy_vip")]
    ]
)


# --- YORDAMCHI FUNKSIYALAR ---

async def check_subscription(bot_instance: Bot, user_id: int) -> bool:
    try:
        member = await bot_instance.get_chat_member(
            chat_id=REQUIRED_CHANNEL, user_id=user_id
        )
        return member.status in [
            ChatMemberStatus.MEMBER,
            ChatMemberStatus.ADMINISTRATOR,
            ChatMemberStatus.CREATOR,
        ]
    except Exception:
        return False


def get_user_mention(user) -> str:
    """Foydalanuvchi ismiga bosganda profiliga o'tiladigan HTML silka yaratadi"""
    first_name = user.first_name if user.first_name else "Foydalanuvchi"
    return f'<a href="tg://user?id={user.id}">{first_name}</a>'


def get_user_username_text(user) -> str:
    """Foydalanuvchi nikini chiqarish"""
    return f"@{user.username}" if user.username else "Mavjud emas"


# --- HANDLERLAR ---


# 1. /start
@router.message(CommandStart())
async def start_handler(message: Message):
    user = message.from_user
    user_mention = get_user_mention(user)
    username = get_user_username_text(user)

    is_subscribed = await check_subscription(message.bot, user.id)

    if not is_subscribed:
        sub_text = (
            f"👋 Assalomu alaykum, {user_mention}! Botimizga xush kelibsiz.\n"
            f"👤 <b>Foydalanuvchi:</b> {user_mention}\n"
            f"🆔 <b>ID:</b> <code>{user.id}</code>\n"
            f"🏷 <b>Niki:</b> {username}\n\n"
            f"⚠️ <b>Botdan foydalanish uchun quyidagi kanallarga obuna bo'lishingiz shart!</b>\n\n"
            f'Obuna bo\'lgach, <b>"✅ Obunani tekshirish"</b> tugmasini bosing.'
        )
        await message.answer(
            text=sub_text,
            reply_markup=get_sub_keyboard(),
            parse_mode=ParseMode.HTML,
        )
    else:
        welcome_text = (
            f"👋 Assalomu alaykum, hurmatli {user_mention}!\n"
            f"🆔 <b>ID:</b> <code>{user.id}</code> | <b>Nik:</b> {username}\n\n"
            f"Bizni tanlaganingiz uchun rahmat! Marhamat, botdan foydalanishingiz mumkin.\n"
            f"✍️ <b>Kino yoki multfilm kodini yuboring...</b>\n\n"
            f"💡 <i>Botimizdan mukammal va reklamalarsiz foydalanish uchun VIP obunalarimizdan xarid qilishingiz mumkin!</i> 💎"
        )
        await message.answer(
            text=welcome_text,
            reply_markup=main_keyboard,
            parse_mode=ParseMode.HTML,
        )


# 2. Obunani tekshirish tugmasi
@router.callback_query(F.data == "check_sub")
async def process_check_sub(callback: CallbackQuery):
    user = callback.from_user
    user_mention = get_user_mention(user)
    username = get_user_username_text(user)

    is_subscribed = await check_subscription(callback.bot, user.id)

    if is_subscribed:
        try:
            await callback.message.delete()
        except Exception:
            pass

        success_text = (
            f"🎉 Hurmatli {user_mention}, bizni tanlaganingiz uchun rahmat!\n"
            f"🆔 <b>ID:</b> <code>{user.id}</code> | <b>Nik:</b> {username}\n\n"
            f"✅ Obuna tasdiqlandi. Marhamat, botdan to'liq foydalanishingiz mumkin!\n\n"
            f"✍️ <b>Kino yoki multfilm kodini yuboring...</b>\n\n"
            f"💎 <i>Eslatma: Botimizdan to'liq va cheklovlarsiz foydalanish hamda eksklyuziv premyeralarni tomosha qilish uchun VIP obunalarimizdan xarid qilishingiz mumkin!</i>"
        )
        await callback.message.answer(
            text=success_text,
            reply_markup=main_keyboard,
            parse_mode=ParseMode.HTML,
        )
        try:
            await callback.answer("✅ Obuna tasdiqlandi!")
        except Exception:
            pass
    else:
        try:
            await callback.answer(
                "❌ Siz hali Telegram kanalimizga obuna bo'lmadingiz!",
                show_alert=True,
            )
        except Exception:
            pass


# 3. 👤 Mening hisobim
@router.message(F.text == "👤 Mening hisobim")
async def my_account_handler(message: Message):
    user = message.from_user
    user_mention = get_user_mention(user)
    username = get_user_username_text(user)

    is_vip = USER_VIP_STATUS.get(user.id, False)

    if is_vip:
        status = "💎 VIP A'zo"
        expire_date = "30 kun"
        vip_info = (
            f"👤 <b>Mening Hisobim:</b> {user_mention}\n"
            f"🆔 <b>ID Raqam:</b> <code>{user.id}</code>\n"
            f"🏷 <b>Telegram Nik:</b> {username}\n\n"
            f"📊 <b>Obuna Holati:</b> {status}\n"
            f"⏳ <b>Amal Qilish Muddati:</b> {expire_date}\n\n"
            f"🔔 <b>BILDIRISHNOMA:</b> VIP xizmatlarimiz uzilib qolmasligi va premyeralarni to'xtovsiz tomosha qilish uchun, obuna tugashiga <b>2-3 kun qolganda</b> to'lovni amalga oshirib obunani yangilashingizni so'raymiz!"
        )
    else:
        status = "⚙️ FREE (Oddiy obuna)"
        vip_info = (
            f"👤 <b>Mening Hisobim:</b> {user_mention}\n"
            f"🆔 <b>ID Raqam:</b> <code>{user.id}</code>\n"
            f"🏷 <b>Telegram Nik:</b> {username}\n\n"
            f"📊 <b>Obuna Holati:</b> {status}\n\n"
            f"💡 <i>Sizda hozircha VIP obuna aktiv emas. Botdan cheklovlarsiz foydalanish uchun VIP obunani harid qilishingiz mumkin:</i>"
        )

    await message.answer(
        text=vip_info,
        reply_markup=tariffs_keyboard,
        parse_mode=ParseMode.HTML,
    )


# 4. ℹ️ Biz haqimizda
@router.message(F.text == "ℹ️ Biz haqimizda")
async def about_handler(message: Message):
    about_text = (
        "🌐 <b>Bizning rasmiy sahifalarimiz</b>\n\n"
        "Bizni ijtimoiy tarmoqlarda kuzatib boring va eng so'nggi kino hamda multfilmlardan xabardor bo'ling!"
    )
    await message.answer(
        text=about_text, reply_markup=about_keyboard, parse_mode=ParseMode.HTML
    )


# 5. ✍️ Yordam va takliflar
@router.message(F.text == "✍️ Yordam va takliflar")
async def help_handler(message: Message):
    help_text = (
        "🛠 <b>Yordam va Takliflar</b>\n\n"
        "Bot bo'yicha savollaringiz, takliflaringiz yoki muammolar bo'lsa, "
        "quyidagi tugma orqali adminga murojaat qilishingiz mumkin:"
    )
    await message.answer(
        text=help_text, reply_markup=help_keyboard, parse_mode=ParseMode.HTML
    )


# 6. 💎 Premium
@router.message(Command("vip"))
@router.message(F.text == "💎 Premium")
async def vip_handler(message: Message):
    text = (
        "💎 <b>Premium va VIP obunalar</b>\n\n"
        "<b>VIP orqali quyidagilarga ega bo'lasiz:</b>\n"
        "• Kanallarga obuna bo'lmasdan kino ko'rish\n"
        "• Reklamalarsiz va cheklovlarsiz foydalanish\n"
        "• Eksklyuziv premyeralarni birinchilardan bo'lib tomosha qilish\n\n"
        "📋 <b>Quyidagi tariflardan birini tanlang:</b>"
    )
    await message.answer(
        text=text, reply_markup=tariffs_keyboard, parse_mode=ParseMode.HTML
    )


# 7. Bosh menyuga qaytish
@router.callback_query(F.data == "back_to_main_menu")
async def back_to_main_menu(callback: CallbackQuery):
    try:
        await callback.message.delete()
    except Exception:
        pass

    user = callback.from_user
    user_mention = get_user_mention(user)

    welcome_text = (
        f"👋 Assalomu alaykum {user_mention}, botimizga xush kelibsiz.\n\n"
        f"✍️ <b>Kino yoki multfilm kodini yuboring...</b>"
    )
    await callback.message.answer(
        text=welcome_text,
        reply_markup=main_keyboard,
        parse_mode=ParseMode.HTML,
    )
    try:
        await callback.answer()
    except Exception:
        pass


# 8. To'lov ma'lumotlari
@router.callback_query(F.data.in_({"buy_1_month", "buy_12_month", "buy_vip"}))
async def process_payment_info(callback: CallbackQuery):
    tariff_names = {
        "buy_1_month": ("1 oylik Premium", "15 000 so'm"),
        "buy_12_month": ("12 oylik Premium", "50 000 so'm"),
        "buy_vip": ("1 oylik VIP Tarif", "25 000 so'm"),
    }
    t_name, price = tariff_names[callback.data]

    payment_text = (
        f"💎 <b>PREMIUM — To'lov ma'lumotlari</b>\n\n"
        f"📦 <b>Tarif:</b> {t_name}\n"
        f"📅 <b>Muddat:</b> 30 kun\n"
        f"💰 <b>Narx:</b> {price}\n"
        f"💳 <b>Tizim:</b> Humo\n"
        f"🔢 <b>Karta:</b> <code>{CARD_NUMBER}</code>\n"
        f"👤 <b>Egasi:</b> {CARD_HOLDER}\n\n"
        f"❗️ <b>To'lovni amalga oshirgach, chekni (skrinshot) ushbu botga rasm shaklida yuboring!</b>"
    )
    await callback.message.edit_text(
        text=payment_text,
        reply_markup=back_to_tariffs_keyboard,
        parse_mode=ParseMode.HTML,
    )
    try:
        await callback.answer()
    except Exception:
        pass


# 9. Tariflarga qaytish
@router.callback_query(F.data == "back_to_tariffs")
async def process_back_to_tariffs(callback: CallbackQuery):
    tariffs_text = (
        "💎 <b>Premium va VIP obuna</b>\n\n"
        "<b>VIP orqali quyidagilarga ega bo'lasiz:</b>\n"
        "• Kanallarga obuna bo'lmasdan kino ko'rish\n"
        "• Reklamalarsiz foydalanish\n"
        "• Yuqori sifatda tomosha qilish\n\n"
        "📋 <b>Quyidagi tariflardan birini tanlang:</b>"
    )
    await callback.message.edit_text(
        text=tariffs_text, reply_markup=tariffs_keyboard, parse_mode=ParseMode.HTML
    )
    try:
        await callback.answer()
    except Exception:
        pass


# 10. Chek yuborilganda (Admin uchun)
@router.message(F.photo)
async def handle_payment_receipt(message: Message):
    user = message.from_user
    user_mention = get_user_mention(user)

    admin_approval_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Tasdiqlash (VIP berish)",
                    callback_data=f"approve_{user.id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌ Rad etish", callback_data=f"reject_{user.id}"
                )
            ],
        ]
    )

    admin_text = (
        f"📥 <b>Yangi to'lov cheki keldi!</b>\n\n"
        f"👤 <b>Foydalanuvchi:</b> {user_mention}\n"
        f"🏷 <b>Username:</b> @{user.username}\n"
        f"🆔 <b>ID:</b> <code>{user.id}</code>\n\n"
        f"To'lovni tekshirib, quyidagi tugmalardan birini tanlang:"
    )

    await message.bot.send_photo(
        chat_id=ADMIN_ID,
        photo=message.photo[-1].file_id,
        caption=admin_text,
        reply_markup=admin_approval_keyboard,
        parse_mode=ParseMode.HTML,
    )

    await message.answer(
        text="✅ <b>Chekingiz qabul qilindi!</b>\n\nAdminlarimiz tomonidan tez orada ko'rib chiqiladi va VIP obunangiz faollashtiriladi.",
        parse_mode=ParseMode.HTML,
    )


# 11. Admin Tasdiqlash / Rad etish
@router.callback_query(F.data.startswith("approve_"))
async def approve_vip(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    USER_VIP_STATUS[user_id] = True

    await callback.bot.send_message(
        chat_id=user_id,
        text="🎉 <b>Tabriklaymiz! Sizning VIP obunangiz muvaffaqiyatli faollashtirildi.</b>\n\nEndi barcha eksklyuziv kino va multfilmlarni cheklovlarsiz tomosha qilishingiz mumkin! 🍿",
        parse_mode=ParseMode.HTML,
    )
    await callback.message.edit_caption(
        caption=f"{callback.message.caption}\n\n✅ <b>VIP berildi.</b>",
        reply_markup=None,
        parse_mode=ParseMode.HTML,
    )
    try:
        await callback.answer("VIP berildi!")
    except Exception:
        pass


@router.callback_query(F.data.startswith("reject_"))
async def reject_vip(callback: CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    await callback.bot.send_message(
        chat_id=user_id,
        text="❌ <b>Afsuski, siz yuborgan to'lov cheki tasdiqlanmadi.</b>\nIltimos, qaytadan to'lov qilib chekni yuboring yoki adminga murojaat qiling.",
        parse_mode=ParseMode.HTML,
    )
    await callback.message.edit_caption(
        caption=f"{callback.message.caption}\n\n❌ <b>To'lov rad etildi.</b>",
        reply_markup=None,
        parse_mode=ParseMode.HTML,
    )
    try:
        await callback.answer("To'lov rad etildi.")
    except Exception:
        pass


# 12. Kod bo'yicha kino/multfilm izlash
@router.message(F.text.isdigit())
async def check_movie_code(message: Message):
    is_subscribed = await check_subscription(message.bot, message.from_user.id)
    if not is_subscribed:
        await message.answer(
            "⚠️ <b>Botdan foydalanish uchun avval kanallarga obuna bo'ling!</b>",
            reply_markup=get_sub_keyboard(),
            parse_mode=ParseMode.HTML,
        )
        return

    code = message.text
    user_id = message.from_user.id
    is_user_vip = USER_VIP_STATUS.get(user_id, False)

    if code in MOVIES_DATABASE:
        item = MOVIES_DATABASE[code]
        item_type = "🎬 Kino" if item.get("type") == "movie" else "🧸 Multfilm"

        if item["is_vip"] and not is_user_vip:
            vip_text = (
                f"🔒 <b>Ushbu {item_type.lower()} faqat VIP Tarif foydalanuvchilari uchun!</b>\n\n"
                f"❗️ Iltimos, tomosha qilish uchun VIP Tarif sotib oling 😊"
            )
            await message.answer(
                text=vip_text,
                reply_markup=vip_only_keyboard,
                parse_mode=ParseMode.HTML,
            )
        else:
            await message.answer_video(
                video=item["file_id"],
                caption=f"{item_type}: <b>{item['title']}</b>\n\n🍿 Yoqimli tomosha!",
                parse_mode=ParseMode.HTML,
            )
    else:
        await message.answer(
            "❌ <b>Bunday kino yoki multfilm kodi topilmadi</b>\n👉 Iltimos, kodni tekshirib qaytadan yuboring.",
            parse_mode=ParseMode.HTML,
        )


async def handle_ping(request):
    return web.Response(text="Bot is live!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle_ping)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await start_web_server()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main()) 
