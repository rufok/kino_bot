import telebot
from telebot import types
from pymongo import MongoClient

# =========================
# 1. BOT TOKENINI BU YERGA YOZING
# =========================
TOKEN = "8092550996:AAFXeS6mtqJBP3mlnCHFmFoqCMre6oykyh4"  # 🔸 Bot tokeningiz
bot = telebot.TeleBot(TOKEN)

# =========================
# 2. OBUNA BO‘LISH KERAK BO‘LGAN KANALLAR
# =========================
CHANNELS = [
    "@rufokkk_121",  # 🔸 foydalanuvchilar obuna bo‘ladigan asosiy kanal
    "@rufokkkkk",    # 🔸 qo‘shimcha kanal bo‘lsa shu yerga qo‘shing
]

# =========================
# 3. VIDEOLAR SAQLANADIGAN KANAL
# =========================
STORAGE_CHANNEL = "@rufok_baza"

# =========================
# 4. MONGO DB ULANISH
# =========================
MONGO_URL = "mongodb+srv://newdeputat1_db_user:fvVRXW2OSaPS42tQ@cluster0.1e0fw4j.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URL)
db = client["kino_bot"]
collection = db["videos"]

# =========================
# 5. FOYDALANUVCHI OBUNA TEKSHIRUVI
# =========================
def check_user(user_id):
    for ch in CHANNELS:
        try:
            status = bot.get_chat_member(ch, user_id).status
            if status in ['left', 'kicked']:
                return False
        except:
            return False
    return True

# =========================
# 6. OBUNA BO‘LMAGAN FOYDALANUVCHIGA SOROV
# =========================
def ask_to_subscribe(chat_id):
    markup = types.InlineKeyboardMarkup()
    for ch in CHANNELS:
        markup.add(types.InlineKeyboardButton(text=f"📢 {ch}", url=f"https://t.me/{ch[1:]}"))
    markup.add(types.InlineKeyboardButton("✅ Tekshirish", callback_data="check"))
    bot.send_message(chat_id, "📺 Iltimos, quyidagi kanallarga obuna bo‘ling:", reply_markup=markup)

# =========================
# 7. VIDEONI KANALDAN OLISH VA MONGO GA SAQLASH
# =========================
@bot.channel_post_handler(content_types=["video"])
def handle_channel_post(message):
    if message.chat.username == STORAGE_CHANNEL.lstrip("@"):
        caption = message.caption if message.caption else "Kod: 1"
        collection.insert_one({
            "file_id": message.video.file_id,
            "caption": caption
        })
        print(f"✅ Video saqlandi: {caption}")

# =========================
# 8. /START BUYRUG‘I
# =========================
@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.from_user.id
    if check_user(user_id):
        bot.send_message(
            message.chat.id,
            "🎬 Xush kelibsiz!\n\nRaqamini yuboring (masalan: 1, 2, 3...) va bot sizga videoni yuboradi."
        )
    else:
        ask_to_subscribe(message.chat.id)

# =========================
# 9. TEKSHIRISH TUGMASI
# =========================
@bot.callback_query_handler(func=lambda call: call.data == "check")
def check_callback(call):
    user_id = call.from_user.id
    if check_user(user_id):
        bot.send_message(call.message.chat.id, "✅ Rahmat! Endi botdan foydalanishingiz mumkin.")
    else:
        bot.send_message(call.message.chat.id, "❌ Hali barcha kanallarga obuna bo‘lmagansiz.")

# =========================
# 10. FOYDALANUVCHI KOD YUBORGANDA VIDEONI OLISH
# =========================
@bot.message_handler(func=lambda message: True)
def get_videos(message):
    user_id = message.from_user.id
    if not check_user(user_id):
        ask_to_subscribe(message.chat.id)
        return

    kod = message.text.strip()
    found_videos = list(collection.find({"caption": {"$regex": f"Kod: {kod}"}}))
    if found_videos:
        bot.send_message(message.chat.id, f"🎞 {len(found_videos)} ta video topildi:")
        for vid in found_videos:
            bot.send_video(
                message.chat.id,
                vid["file_id"],
                caption=vid["caption"]
            )
    else:
        bot.send_message(message.chat.id, "❌ Bunday kodli video topilmadi.")

# =========================
# 11. BOTNI ISHGA TUSHIRISH
# =========================
print("🤖 Bot ishga tushdi...")
bot.infinity_polling()
