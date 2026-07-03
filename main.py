import os
import telebot
from telebot import types
import google.generativeai as genai

# PythonAnywhere uchun tokenlarni to'g'ridan-to'g'ri yozamiz
# Iltimos, bu yerga o'z tokenlaringizni qo'ying!
TELEGRAM_TOKEN = "8864548284:AAFUNukKoI5BxSyx7xZjVekYWTN7fWByKCA"
GEMINI_API_KEY = "AQ.Ab8RN6KFxQccKt_ZCPyfgo0wWjtvc9vY9shJbp7eT5q0KrSMwQ"

# AI va Botni sozlash
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')
bot = telebot.TeleBot(TELEGRAM_TOKEN)

# Foydalanuvchi holatlarini saqlash uchun lug'at
user_states = {}

@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton("Vocabulary", callback_data='VOCAB')
    btn2 = types.InlineKeyboardButton("AI Speaking", callback_data='SPEAK')
    markup.add(btn1, btn2)
    bot.send_message(message.chat.id, "Salom! Men sizga ingliz tilini o'rganishda yordam beraman. Qaysi rejimdan boshlaymiz?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    user_states[call.message.chat.id] = call.data
    if call.data == 'VOCAB':
        bot.send_message(call.message.chat.id, "AI Vocabulary rejimi! O'rganmoqchi bo'lgan so'zingizni yuboring:")
    elif call.data == 'SPEAK':
        bot.send_message(call.message.chat.id, "AI Speaking rejimi! O'zingizni tanishtiring:")

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    chat_id = message.chat.id
    mode = user_states.get(chat_id)

    if mode == 'VOCAB':
        prompt = f"""
        Sen studentlarga yordam beradigan professional ingliz tili botisan.
        "{message.text}" so'zi uchun quyidagilarni aniq va tushunarli qilib yozib ber:
        - Definition (Oddiy ingliz tilida).
        - Uzbek translation.
        - 2 ta real hayotiy misol.
        - Synonyms & Antonyms.
        - Bu so'zni IELTS Speakingda qanday ishlatsa bo'ladi? (Qisqa maslahat).
        """
        response = model.generate_content(prompt).text
        bot.send_message(chat_id, response)

    elif mode == 'SPEAK':
        prompt = f"""
        Sen ingliz tili o'qituvchisi va do'stona mentorsan. Student bilan ingliz tilida suhbatlashyapsan.
        Foydalanuvchi javobi: {message.text}.

        Vazifalaring:
        1. Agar bu birinchi xabar bo'lsa, salomlash, hol-ahvol so'ra va "Let's talk about life, jobs, environment, and our dreams" kabi mavzularni taklif qil.
        2. Agar student allaqachon gapirgan bo'lsa, avval uning fikriga qisqacha munosabat bildir.
        3. Undan keyin uning xatolarini (Grammar mistakes) tuzatib ber.
        4. O'sha gapni yanada "native-like" (tabiiyroq) aytish uchun yaxshiroq so'zlar/iboralar tavsiya qil.
        5. Suhbatni davom ettirish uchun unga yangi savol ber.
        """
        response = model.generate_content(prompt).text
        bot.send_message(chat_id, response)
    else:
        bot.send_message(chat_id, "Iltimos, /start buyrug'ini bosing va rejimni tanlang.")

if __name__ == "__main__":
    print("Bot ishga tushdi...")
    bot.infinity_polling()