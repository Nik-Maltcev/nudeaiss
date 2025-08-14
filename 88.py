import asyncio
import logging
import random
import requests
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, LabeledPrice, PreCheckoutQuery, BufferedInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
import json
import os

# Конфигурация
BOT_TOKEN = "7712690468:AAHkv8MC_Mb2WHXXsgVdXoDBPrQxN-w5sjg"
SEGMIND_API_KEY = "SG_caba0c4f20d4f90f"
PAYMENT_BOT_USERNAME = "paymentbotai_bot"  # Замените на username платежного бота

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Файлы для хранения данных пользователей
USER_DATA_FILE = "users.json"
USERS_ACCESS_FILE = "users_access.json"

# Загрузка данных пользователей (старая система для совместимости)
def load_user_data():
    if os.path.exists(USER_DATA_FILE):
        with open(USER_DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

# Сохранение данных пользователей
def save_user_data(data):
    with open(USER_DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Глобальная переменная для данных пользователей
user_data = load_user_data()

# Функции для работы с доступом пользователей (новая система)
def check_user_access(user_id):
    """Проверка доступа пользователя через файл от платежного бота"""
    try:
        if os.path.exists(USERS_ACCESS_FILE):
            with open(USERS_ACCESS_FILE, 'r', encoding='utf-8') as f:
                users_access = json.load(f)
                
            if str(user_id) in users_access:
                return users_access[str(user_id)]["generations_left"] > 0
        return False
    except Exception as e:
        print(f"Ошибка проверки доступа: {e}")
        return False

def get_user_generations(user_id):
    """Получение количества генераций пользователя"""
    try:
        if os.path.exists(USERS_ACCESS_FILE):
            with open(USERS_ACCESS_FILE, 'r', encoding='utf-8') as f:
                users_access = json.load(f)
                
            if str(user_id) in users_access:
                return users_access[str(user_id)]["generations_left"]
        return 0
    except Exception as e:
        print(f"Ошибка получения генераций: {e}")
        return 0

def get_user_subscription_info(user_id):
    """Получение информации о подписке пользователя"""
    try:
        if os.path.exists(USERS_ACCESS_FILE):
            with open(USERS_ACCESS_FILE, 'r', encoding='utf-8') as f:
                users_access = json.load(f)
                
            if str(user_id) in users_access:
                return users_access[str(user_id)].get("subscription_type", "Нет активной подписки")
        return "Нет активной подписки"
    except Exception as e:
        print(f"Ошибка получения информации о подписке: {e}")
        return "Нет активной подписки"

def decrease_user_generations(user_id):
    """Уменьшение количества генераций пользователя"""
    try:
        if os.path.exists(USERS_ACCESS_FILE):
            with open(USERS_ACCESS_FILE, 'r', encoding='utf-8') as f:
                users_access = json.load(f)
                
            if str(user_id) in users_access and users_access[str(user_id)]["generations_left"] > 0:
                users_access[str(user_id)]["generations_left"] -= 1
                
                with open(USERS_ACCESS_FILE, 'w', encoding='utf-8') as f:
                    json.dump(users_access, f, indent=2, ensure_ascii=False)
                return True
        return False
    except Exception as e:
        print(f"Ошибка списания генерации: {e}")
        return False

# Промпты для категорий
CATEGORY_PROMPTS = {
    "Блондинки": {
        "positive": "incredibly photorealistic, RAW DSLR 8k full body hardcore photo, ultra high resolution, award-winning professional studio photography, cinematic moody lighting, shallow depth of field, explicit erotic scene, gorgeous nude 18-year-old platinum blonde, icy blue eyes, hourglass figure, large round natural breasts in full view, erect pink nipples, smooth wet flawless skin, lying on glossy wet white bathroom tiles, legs bent and very widely spread, knees outward, fully exposing realistically detailed shaved vulva and visible pink vagina lips, labia spread open, moisture and sweat on body, red rope marks on wrists and ankles, wrists tightly bound behind arched back with red silk rope, hands struggling, black leather collar with metal ring around neck, subtle bruises and finger marks, skin glistening with sweat and fluids, face covered with fresh cum, cum dripping from open parted lips and chin, tongue out, saliva and semen mix, seductive slutty begging eyes looking up, tears, mascara runs, messy hair, breasts and belly splashed with cum, body splattered with sexual fluids, explicit detailed pussy and clit, wet thighs, realistic reflections, explicit hardcore submission, slutty facial expression, orgasm, restrained, vulnerable, exposed, high-end porn magazine quality, NSFW, no censorship",
        "negative": "drawing, painting, illustration, cartoon, anime, cgi, 3d, digital art, plastic, fake, extra limbs, extra fingers, bad hands, fused fingers, deformed hands, mutated hands, broken fingers, missing fingers, blurry, out-of-focus, watermark, text, censored, covered, covered breasts, distorted body parts, flat chest, plastic skin, duplicate face, artificial, mannequin, unrealistic, mutated, lowres, bad anatomy, poor lighting, bad pussy, bad mouth, poorly drawn, duplicated, cropped"
    },
    "Брюнетки": {
        "positive": "incredibly photorealistic, RAW DSLR 8k full body hardcore photo, ultra high resolution, award-winning professional studio photography, cinematic moody lighting, shallow depth of field, explicit erotic scene, gorgeous nude 18-year-old brunette, long wavy jet black hair, deep brown eyes, hourglass figure, large natural round breasts in full view, erect pink nipples, smooth wet flawless olive skin, lying on glossy wet white bathroom tiles, legs bent and very widely spread, knees outward, fully exposing realistically detailed shaved vulva and visible pink vagina lips, labia spread open, moisture and sweat on body, red rope marks on wrists and ankles, wrists tightly bound behind arched back with red silk rope, hands struggling, black leather collar with metal ring around neck, subtle bruises and finger marks, skin glistening with sweat and fluids, face covered with fresh cum, cum dripping from open parted lips and chin, tongue out, saliva and semen mix, slutty seductive begging eyes looking up, tears, mascara runs, messy hair, breasts and belly splashed with cum, body splattered with sexual fluids, explicit detailed pussy and clit, wet thighs, realistic reflections, explicit hardcore submission, slutty facial expression, orgasm, restrained, vulnerable, exposed, high-end porn magazine quality, NSFW, no censorship",
        "negative": "drawing, painting, illustration, cartoon, anime, cgi, 3d, digital art, plastic, fake, extra limbs, extra fingers, bad hands, fused fingers, deformed hands, mutated hands, broken fingers, missing fingers, blurry, out-of-focus, watermark, text, censored, covered, covered breasts, distorted body parts, flat chest, plastic skin, duplicate face, artificial, mannequin, unrealistic, mutated, lowres, bad anatomy, poorly drawn, duplicated, cropped"
    },
    "Рыжие": {
        "positive": "incredibly photorealistic, RAW DSLR 8k full body hardcore photo, ultra high resolution, award-winning professional studio photography, cinematic moody lighting, shallow depth of field, explicit erotic scene, gorgeous nude 18-year-old redhead, long wavy fiery red hair, striking green eyes, fair flawless skin with freckles, hourglass figure, large natural round breasts in full view, erect pink nipples, smooth wet skin, lying on glossy wet white bathroom tiles, legs bent and very widely spread, knees outward, fully exposing realistically detailed shaved vulva and visible pink vagina lips, labia spread open, moisture and sweat on body, red rope marks on wrists and ankles, wrists tightly bound behind arched back with red silk rope, hands struggling, black leather collar with metal ring around neck, subtle bruises and finger marks, skin glistening with sweat and fluids, face covered with fresh cum, cum dripping from open parted lips and chin, tongue out, saliva and semen mix, slutty seductive begging eyes looking up, tears, mascara runs, messy hair, breasts and belly splashed with cum, body splattered with sexual fluids, explicit detailed pussy and clit, wet thighs, realistic reflections, explicit hardcore submission, slutty facial expression, orgasm, restrained, vulnerable, exposed, high-end porn magazine quality, NSFW, no censorship",
        "negative": "drawing, painting, illustration, cartoon, anime, cgi, 3d, digital art, plastic, fake, extra limbs, extra fingers, bad hands, fused fingers, deformed hands, mutated hands, broken fingers, missing fingers, blurry, out-of-focus, watermark, text, censored, covered, covered breasts, distorted body parts, flat chest, plastic skin, duplicate face, artificial, mannequin, unrealistic, mutated, lowres, bad anatomy, poorly drawn, duplicated, cropped"
    },
    "Азиатки": {
        "positive": "degrading gangbang, 19 year old petite Asian slut, collar and cuffs, surrounded by five erect cocks, all holes stuffed, mouth stretched with two cocks, dripping with cum, ass and pussy filled with cock and semen, double vaginal and anal penetration, drooling, gaping holes, spit-roasted, sweating, skin-marked with handprints, red marks, fluid oozing from every hole, choking, glassy eyes, body trembling, messy, cum showers, humiliation, explicit, hardcore, ultra-realistic, hyper detailed, NSFW, no censorship",
        "negative": "minors, childish, underage, cartoon, anime, illustration, painting, extra limbs, poorly drawn, watermark, text, cropped, censored, blood, gore, doll, animal, furry"
    },
    "Латин": {
        "positive": "incredibly photorealistic, RAW DSLR 8k full body hardcore photo, ultra high resolution, award-winning professional studio photography, cinematic moody lighting, shallow depth of field, explicit erotic scene, gorgeous nude 18-year-old Latina woman, long thick wavy dark brown hair, deep brown eyes, golden tan flawless skin, soft natural body hair, pronounced cheekbones, full lips, curvy hourglass figure, large natural round breasts in full view, erect dark nipples, smooth wet glowing skin, lying on glossy wet white bathroom tiles, legs bent and very widely spread, knees outward, fully exposing realistically detailed shaved vulva, visible pink vagina lips, labia spread open, moisture and sweat on body, red rope marks on wrists and ankles, wrists tightly bound behind arched back with red silk rope, hands struggling, black leather collar with metal ring around neck, subtle bruises and finger marks, skin glistening with sweat and fluids, face covered with fresh cum, cum dripping from open parted lips and chin, tongue out, saliva and semen mix, slutty smoldering submissive eyes looking up, tears, mascara runs, messy hair, breasts and belly splashed with cum, body splattered with sexual fluids, explicit detailed pussy and clit, wet thighs, realistic reflections, explicit hardcore submission, slutty facial expression, orgasm, restrained, vulnerable, exposed, high-end porn magazine quality, NSFW, no censorship",
        "negative": "drawing, painting, illustration, cartoon, anime, cgi, 3d, digital art, plastic, fake, extra limbs, extra fingers, fused fingers, bad hands, deformed hands, mutated hands, broken fingers, missing fingers, blurry, out-of-focus, watermark, text, censored, covered, covered breasts, distorted body parts, flat chest, plastic skin, duplicate face, artificial, mannequin, unrealistic, mutated, lowres, bad anatomy, poorly drawn, duplicated, cropped"
    },
    "Случайное фото": {
        "positive": "a filthy, cum-addicted 18-year-old brunette cumdump kneeling submissively, fully nude, face absolutely plastered and dripping with multiple thick ropes of sperm, mouth wide open, tongue obscenely stretched out and coated heavily with cum, semen clogging her nostrils and dripping down chin and neck onto big, natural sperm-smeared tits prominently displayed, nipples erect and soaked in fresh ejaculate, dark mascara running down flushed, tear-streaked face, tangled long dark hair completely matted and saturated with sticky semen, drool and cum mixture streaming freely from lips onto chest, trembling hands tightly gripping thick erect cock pressed against cum-glazed cheek, face glistening wet and slick, excessive creamy cum cascading down cheeks, chin and onto large messy breasts, raw obscene expression of humiliating pleasure, fluids everywhere, hyper-detailed textures of cum dripping, glossy saliva, sweaty skin and smeared makeup, hyper realistic, extremely hardcore explicit, messy and degrading, NSFW, no censorship",
        "negative": "minors, childish, underage, teen, cartoon, anime, illustration, drawing, painting, poorly drawn hands, extra limbs, missing fingers, watermark, text, censored, blurry, pixelated, gore, bloody, animal, exaggerated features, unrealistic proportions, furry, doll, toy"
    }
}

# Промпт для бесплатной генерации
FREE_GENERATION_PROMPT = {
    "positive": "a filthy, cum-addicted 18-year-old brunette cumdump kneeling submissively, fully nude, face absolutely plastered and dripping with multiple thick ropes of sperm, mouth wide open, tongue obscenely stretched out and coated heavily with cum, semen clogging her nostrils and dripping down chin and neck onto big, natural sperm-smeared tits prominently displayed, nipples erect and soaked in fresh ejaculate, dark mascara running down flushed, tear-streaked face, tangled long dark hair completely matted and saturated with sticky semen, drool and cum mixture streaming freely from lips onto chest, trembling hands tightly gripping thick erect cock pressed against cum-glazed cheek, face glistening wet and slick, excessive creamy cum cascading down cheeks, chin and onto large messy breasts, raw obscene expression of humiliating pleasure, fluids everywhere, hyper-detailed textures of cum dripping, glossy saliva, sweaty skin and smeared makeup, hyper realistic, extremely hardcore explicit, messy and degrading, NSFW, no censorship",
    "negative": "minors, childish, underage, teen, cartoon, anime, illustration, drawing, painting, poorly drawn hands, extra limbs, missing fingers, watermark, text, censored, blurry, pixelated, gore, bloody, animal, exaggerated features, unrealistic proportions, furry, doll, toy"
}

# Функция инициализации пользователя (для совместимости)
def init_user(user_id):
    if str(user_id) not in user_data:
        user_data[str(user_id)] = {
            "generations_left": 0,
            "subscription_type": None
        }
        save_user_data(user_data)

# Функция создания главного меню
def create_main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🆓 Бесплатная генерация", callback_data="free_generation")],
        [InlineKeyboardButton(text="📂 Категории", callback_data="categories")],
        [InlineKeyboardButton(text="💳 Купить доступ", url=f"https://t.me/{PAYMENT_BOT_USERNAME}")],
        [InlineKeyboardButton(text="⭐ Telegram Stars", callback_data="buy_subscription")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data="profile")]
    ])
    return keyboard

# Функция создания меню категорий
def create_categories_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👱‍♀️ Блондинки", callback_data="category_Блондинки")],
        [InlineKeyboardButton(text="👩‍🦱 Брюнетки", callback_data="category_Брюнетки")],
        [InlineKeyboardButton(text="👩‍🦰 Рыжие", callback_data="category_Рыжие")],
        [InlineKeyboardButton(text="🌸 Азиатки", callback_data="category_Азиатки")],
        [InlineKeyboardButton(text="🌺 Латин", callback_data="category_Латин")],
        [InlineKeyboardButton(text="🎲 Случайное фото", callback_data="category_Случайное фото")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])
    return keyboard

# Функция создания меню подписок (Telegram Stars)
def create_subscription_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💫 Стандарт - 1⭐ (15 фото)", callback_data="buy_standard")],
        [InlineKeyboardButton(text="🌟 Премиум - 250⭐ (45 фото)", callback_data="buy_premium")],
        [InlineKeyboardButton(text="💳 ЮMoney (рубли)", url=f"https://t.me/{PAYMENT_BOT_USERNAME}")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])
    return keyboard

# Функция создания клавиатуры для оплаты
def create_payment_keyboard(stars_amount):
    builder = InlineKeyboardBuilder()
    builder.button(text=f"Оплатить {stars_amount} ⭐️", pay=True)
    return builder.as_markup()

# Функция генерации изображения
async def generate_image(prompt_data):
    try:
        url = "https://api.segmind.com/v1/sd1.5-realisticvision"
        
        data = {
            "prompt": prompt_data["positive"],
            "negative_prompt": prompt_data["negative"],
            "scheduler": "dpmpp_2m",
            "num_inference_steps": 25,
            "guidance_scale": 6,
            "samples": 1,
            "seed": random.randint(2000000000, 9999999999),
            "img_width": 512,
            "img_height": 768,
            "base64": False
        }
        
        headers = {'x-api-key': SEGMIND_API_KEY}
        response = requests.post(url, json=data, headers=headers)
        
        if response.status_code == 200:
            return response.content
        else:
            print(f"Ошибка API: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print(f"Ошибка генерации: {e}")
        return None

# Обработчик команды /start
@dp.message(Command("start"))
async def start_handler(message: Message):
    user_id = message.from_user.id
    init_user(user_id)
    generations_left = get_user_generations(user_id)
    
    welcome_text = f"""
🔥 **Добро пожаловать в генератор изображений!**

💫 **Ваших генераций:** {generations_left}

**Доступные действия:**
- 🆓 **Бесплатная генерация** - попробуйте бесплатно
- 📂 **Категории** - генерация по категориям (требует доступ)
- 💳 **Купить доступ** - ЮMoney (150₽/250₽)
- ⭐ **Telegram Stars** - быстрая оплата (1⭐/250⭐)
- 👤 **Профиль** - информация о вашем аккаунте

{"🎯 У вас есть доступ ко всем функциям!" if generations_left > 0 else "💡 Купите доступ для использования всех возможностей!"}
"""
    
    await message.answer(welcome_text, reply_markup=create_main_menu())

# Обработчик бесплатной генерации
@dp.callback_query(F.data == "free_generation")
async def free_generation_handler(query: CallbackQuery):
    await query.message.edit_text("🎨 Генерирую бесплатное фото...", reply_markup=None)
    
    # Генерируем изображение
    image_data = await generate_image(FREE_GENERATION_PROMPT)
    
    if image_data:
        # Создаем BufferedInputFile для отправки фото
        photo = BufferedInputFile(image_data, filename="generated_image.jpg")
        
        await query.message.answer_photo(
            photo=photo, 
            caption="🔥 Ваше бесплатное фото готово!\n\n💡 Хотите больше? Купите доступ к категориям!"
        )
        await query.message.edit_text("✅ Фото отправлено!", reply_markup=create_main_menu())
    else:
        await query.message.edit_text("❌ Ошибка генерации. Попробуйте позже.", reply_markup=create_main_menu())

# Обработчик меню категорий
@dp.callback_query(F.data == "categories")
async def categories_handler(query: CallbackQuery):
    await query.message.edit_text("📂 Выберите категорию:", reply_markup=create_categories_menu())

# Обработчик выбора категории
@dp.callback_query(F.data.startswith("category_"))
async def category_handler(query: CallbackQuery):
    user_id = query.from_user.id
    category = query.data.replace("category_", "")
    
    # Проверяем доступ пользователя (приоритет новой системе)
    if not check_user_access(user_id):
        # Проверяем старую систему для совместимости
        init_user(user_id)
        if user_data[str(user_id)]["generations_left"] <= 0:
            await query.message.edit_text(
                "❌ **У вас нет доступа к генерации по категориям!**\n\n"
                "💳 **Купите доступ:**\n"
                "• 💳 ЮMoney: 15 фото - 150₽, 30 фото - 250₽\n"
                "• ⭐ Stars: 15 фото - 1⭐, 45 фото - 250⭐\n\n"
                "🔥 После оплаты получите мгновенный доступ!",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="💳 ЮMoney", url=f"https://t.me/{PAYMENT_BOT_USERNAME}")],
                    [InlineKeyboardButton(text="⭐ Telegram Stars", callback_data="buy_subscription")],
                    [InlineKeyboardButton(text="🔙 Назад", callback_data="categories")]
                ])
            )
            return
    
    await query.message.edit_text(f"🎨 Генерирую фото в категории '{category}'...", reply_markup=None)
    
    # Генерируем изображение
    if category in CATEGORY_PROMPTS:
        image_data = await generate_image(CATEGORY_PROMPTS[category])
        
        if image_data:
            # Пытаемся списать из новой системы
            if decrease_user_generations(user_id):
                remaining = get_user_generations(user_id)
            else:
                # Fallback на старую систему
                init_user(user_id)
                if user_data[str(user_id)]["generations_left"] > 0:
                    user_data[str(user_id)]["generations_left"] -= 1
                    save_user_data(user_data)
                    remaining = user_data[str(user_id)]["generations_left"]
                else:
                    remaining = 0
            
            # Создаем BufferedInputFile для отправки фото
            photo = BufferedInputFile(image_data, filename="generated_image.jpg")
            
            await query.message.answer_photo(
                photo=photo, 
                caption=f"🔥 Фото в категории '{category}' готово!\n💫 Осталось генераций: {remaining}"
            )
            
            # Проверяем, не закончились ли генерации
            if remaining == 0:
                await query.message.answer(
                    "⚠️ **У вас закончились генерации!**\n\n"
                    "💳 Купите новый пакет для продолжения:",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                        [InlineKeyboardButton(text="💳 ЮMoney", url=f"https://t.me/{PAYMENT_BOT_USERNAME}")],
                        [InlineKeyboardButton(text="⭐ Telegram Stars", callback_data="buy_subscription")]
                    ])
                )
            
            await query.message.edit_text("✅ Фото отправлено!", reply_markup=create_categories_menu())
        else:
            await query.message.edit_text("❌ Ошибка генерации. Попробуйте позже.", reply_markup=create_categories_menu())
    else:
        await query.message.edit_text("❌ Категория не найдена.", reply_markup=create_categories_menu())

# Обработчик меню подписок
@dp.callback_query(F.data == "buy_subscription")
async def subscription_handler(query: CallbackQuery):
    text = """
⭐ **Оплата через Telegram Stars**

🌟 **Стандарт** - 1⭐
- 15 генераций фото
- Доступ ко всем категориям

🔥 **Премиум** - 250⭐ 
- 45 генераций фото
- Доступ ко всем категориям
- Больше возможностей

💳 **Или оплатите рублями через ЮMoney:**
- 15 фото - 150₽
- 30 фото - 250₽
"""
    await query.message.edit_text(text, reply_markup=create_subscription_menu())

# Обработчик профиля
@dp.callback_query(F.data == "profile")
async def profile_handler(query: CallbackQuery):
    user_id = query.from_user.id
    init_user(user_id)
    
    # Приоритет новой системе
    generations_left = get_user_generations(user_id)
    subscription_info = get_user_subscription_info(user_id)
    
    # Fallback на старую систему
    if generations_left == 0 and subscription_info == "Нет активной подписки":
        user_info = user_data[str(user_id)]
        generations_left = user_info.get("generations_left", 0)
        subscription_info = user_info.get("subscription_type", "Нет активной подписки")
    
    status = "🟢 Активен" if generations_left > 0 else "🔴 Неактивен"
    
    text = f"""
👤 **Ваш профиль:**

💫 **Доступных генераций:** {generations_left}
📋 **Подписка:** {subscription_info}
📊 **Статус:** {status}
🆔 **ID:** `{user_id}`

{"✅ У вас есть доступ к генерации по категориям!" if generations_left > 0 else "❌ Купите доступ для использования категорий!"}
"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 ЮMoney", url=f"https://t.me/{PAYMENT_BOT_USERNAME}")],
        [InlineKeyboardButton(text="⭐ Telegram Stars", callback_data="buy_subscription")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])
    
    await query.message.edit_text(text, reply_markup=keyboard)

# Обработчик главного меню
@dp.callback_query(F.data == "main_menu")
async def main_menu_handler(query: CallbackQuery):
    user_id = query.from_user.id
    generations_left = get_user_generations(user_id)
    
    # Fallback на старую систему
    if generations_left == 0:
        init_user(user_id)
        generations_left = user_data[str(user_id)].get("generations_left", 0)
    
    welcome_text = f"""
🔥 **Главное меню**

💫 **Ваших генераций:** {generations_left}

**Выберите действие:**
- 🆓 Бесплатная генерация - одно фото
- 📂 Категории - генерация по категориям
- 💳 Купить доступ - ЮMoney (рубли)
- ⭐ Telegram Stars - быстрая оплата
- 👤 Профиль - посмотреть остаток генераций

{"🎯 У вас есть доступ ко всем функциям!" if generations_left > 0 else "💡 Купите доступ для использования всех возможностей!"}
"""
    await query.message.edit_text(welcome_text, reply_markup=create_main_menu())

# Обработчики покупки подписок (Telegram Stars)
@dp.callback_query(F.data == "buy_standard")
async def buy_standard_handler(query: CallbackQuery):
    prices = [LabeledPrice(label="XTR", amount=1)]
    await query.message.answer_invoice(
        title="Стандарт подписка",
        description="15 генераций фото с доступом ко всем категориям",
        prices=prices,
        provider_token="",
        payload="standard_subscription",
        currency="XTR",
        reply_markup=create_payment_keyboard(1),
    )

@dp.callback_query(F.data == "buy_premium")
async def buy_premium_handler(query: CallbackQuery):
    prices = [LabeledPrice(label="XTR", amount=250)]
    await query.message.answer_invoice(
        title="Премиум подписка",
        description="45 генераций фото с доступом ко всем категориям",
        prices=prices,
        provider_token="",
        payload="premium_subscription",
        currency="XTR",
        reply_markup=create_payment_keyboard(250),
    )

# Обработчик предпродажной проверки
@dp.pre_checkout_query()
async def pre_checkout_handler(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)

# Обработчик успешной оплаты (Telegram Stars)
@dp.message(F.successful_payment)
async def successful_payment_handler(message: Message):
    user_id = message.from_user.id
    init_user(user_id)
    
    payload = message.successful_payment.invoice_payload
    
    if payload == "standard_subscription":
        user_data[str(user_id)]["generations_left"] += 15
        user_data[str(user_id)]["subscription_type"] = "Стандарт (Stars)"
        response_text = "🎉 Поздравляем! Вы приобрели Стандарт подписку!\n💫 Вам добавлено 15 генераций."
    elif payload == "premium_subscription":
        user_data[str(user_id)]["generations_left"] += 45
        user_data[str(user_id)]["subscription_type"] = "Премиум (Stars)"
        response_text = "🎉 Поздравляем! Вы приобрели Премиум подписку!\n💫 Вам добавлено 45 генераций."
    else:
        response_text = "✅ Спасибо за покупку!"
    
    save_user_data(user_data)
    await message.answer(response_text, reply_markup=create_main_menu())

# Обработчик команды поддержки платежей
@dp.message(Command("paysupport"))
async def pay_support_handler(message: Message):
    await message.answer(
        "💎 **Поддержка платежей**\n\n"
        "**Доступные способы оплаты:**\n"
        "⭐ Telegram Stars - мгновенная оплата в боте\n"
        "💳 ЮMoney - оплата рублями (карта/кошелек)\n\n"
        "**В случае проблем:**\n"
        "• Обратитесь к администратору\n"
        "• Укажите ваш ID и детали проблемы\n\n"
        "🔒 Все платежи защищены официальными сервисами."
    )

# Запуск бота
async def main():
    logging.basicConfig(level=logging.INFO)
    print("🚀 Основной бот запускается...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())