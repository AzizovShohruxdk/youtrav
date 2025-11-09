import asyncio
from aiogram import Bot, Dispatcher
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.filters import CommandStart
from config import BOT_TOKEN, ADMIN_CHAT_ID, CHANNEL_ID

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# === Состояния формы ===
class BookingForm(StatesGroup):
    language = State()
    destination = State()
    dates = State()
    name = State()
    contact = State()
    comment = State()

# === Тексты на разных языках ===
TEXTS = {
    "🇷🇺 Русский": {
        "dates": "📅 Отлично! Укажите даты поездки (например: 12–17 мая).",
        "name": "👤 Как вас зовут?",
        "contact": "📞 Укажите номер телефона или Telegram для связи.",
        "comment": "💬 Есть ли особые пожелания или комментарии? (Если нет, напишите 'нет')",
        "done": "✅ Ваша заявка принята! Наш менеджер скоро свяжется с вами."
    },
    "🇺🇸 English": {
        "dates": "📅 Great! Please provide your travel dates (e.g., May 12–17).",
        "name": "👤 What's your name?",
        "contact": "📞 Provide your phone number or Telegram for contact.",
        "comment": "💬 Any special requests or comments? (If none, write 'no')",
        "done": "✅ Your booking request is accepted! Our manager will contact you soon."
    },
    "🇺🇿 O'zbek": {
        "dates": "📅 Zo'r! Safar sanalarini kiriting (masalan: 12–17 may).",
        "name": "👤 Ismingiz nima?",
        "contact": "📞 Bog‘lanish uchun telefon raqamingiz yoki Telegramingizni kiriting.",
        "comment": "💬 Maxsus istaklar yoki izohlar bormi? (Agar yo‘q bo‘lsa, 'yo‘q' deb yozing)",
        "done": "✅ Sizning arizangiz qabul qilindi! Menejerimiz tez orada siz bilan bog‘lanadi."
    }
}

# === Старт и выбор языка ===
@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇷🇺 Русский")],
            [KeyboardButton(text="🇺🇸 English")],
            [KeyboardButton(text="🇺🇿 O'zbek")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await message.answer(
        "Выберите язык / Select language / Tilni tanlang:",
        reply_markup=keyboard
    )
    await state.set_state(BookingForm.language)

@dp.message(BookingForm.language)
async def set_language(message: Message, state: FSMContext):
    lang = message.text
    if lang not in TEXTS:
        await message.answer(
            "Пожалуйста, выберите язык с кнопки / Please choose language from buttons / Iltimos, tugmalardan tilni tanlang"
        )
        return
    await state.update_data(language=lang)
    # Первый вопрос
    if lang == "🇷🇺 Русский":
        await message.answer("👋 Привет! Я помогу вам забронировать отель.\nКуда хотите поехать?")
    elif lang == "🇺🇸 English":
        await message.answer("👋 Hi! I will help you book a hotel.\nWhere do you want to go?")
    elif lang == "🇺🇿 O'zbek":
        await message.answer("👋 Salom! Men sizga mehmonxonani bron qilishda yordam beraman.\nQayerga borishni xohlaysiz?")
    await state.set_state(BookingForm.destination)

# === Вопросы ===
@dp.message(BookingForm.destination)
async def get_destination(message: Message, state: FSMContext):
    await state.update_data(destination=message.text)
    data = await state.get_data()
    await message.answer(TEXTS[data["language"]]["dates"])
    await state.set_state(BookingForm.dates)

@dp.message(BookingForm.dates)
async def get_dates(message: Message, state: FSMContext):
    await state.update_data(dates=message.text)
    data = await state.get_data()
    await message.answer(TEXTS[data["language"]]["name"])
    await state.set_state(BookingForm.name)

@dp.message(BookingForm.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    data = await state.get_data()
    await message.answer(TEXTS[data["language"]]["contact"])
    await state.set_state(BookingForm.contact)

@dp.message(BookingForm.contact)
async def get_contact(message: Message, state: FSMContext):
    await state.update_data(contact=message.text)
    data = await state.get_data()
    await message.answer(TEXTS[data["language"]]["comment"])
    await state.set_state(BookingForm.comment)

@dp.message(BookingForm.comment)
async def finish(message: Message, state: FSMContext):
    await state.update_data(comment=message.text)
    data = await state.get_data()

    text = (
        f"🆕 <b>Новая заявка на бронирование</b>\n\n"
        f"🌍 Направление: {data['destination']}\n"
        f"📅 Даты: {data['dates']}\n"
        f"👤 Имя: {data['name']}\n"
        f"📞 Контакт: {data['contact']}\n"
        f"💬 Комментарий: {data['comment']}\n\n"
        "#travel #заявка"
    )

    await bot.send_message(ADMIN_CHAT_ID, text, parse_mode="HTML")
    if CHANNEL_ID != 0:
        try:
            await bot.send_message(CHANNEL_ID, text, parse_mode="HTML")
        except Exception:
            pass

    await message.answer(TEXTS[data["language"]]["done"])
    await state.clear()

# === Запуск polling ===
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
