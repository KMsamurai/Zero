import requests
import time
import json
import os

BOT_TOKEN = "8919385620:AAHdb5sYRD_YsDHgkuZ8LYv5EoYE19MJUQ0"
API_KEY = "son of the b*itch"

# فایل‌های ذخیره
DATA_FILE = "users_data.json"

def load_users():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_users(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_updates(offset=0):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates?offset={offset}"
    return requests.get(url).json()

def send_message(chat_id, text, reply_markup=None):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    requests.post(url, json=data)

def answer_callback(callback_id, text="", show_alert=False):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/answerCallbackQuery"
    requests.post(url, json={"callback_query_id": callback_id, "text": text, "show_alert": show_alert})

def delete_message(chat_id, message_id):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/deleteMessage"
    requests.post(url, json={"chat_id": chat_id, "message_id": message_id})

def ask_ai(prompt, lang="farsi"):
    systems = {
        "farsi": "فقط به فارسی روان صحبت کن. اسم کاربر رو بدون مقدمه صدا بزن.",
        "english": "Speak only in English.",
        "italy": "Parla solo in italiano.",
        "france": "Parle uniquement en français."
    }
    
    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": "llama-3.1-8b-instant",
            "messages": [
                {"role": "system", "content": f"اسم تو زیرو هست. {systems.get(lang, systems['farsi'])}"},
                {"role": "user", "content": prompt}
            ]
        }
    )
    return response.json()['choices'][0]['message']['content']

# کیبورد منوی اصلی
def main_menu():
    return {
        "inline_keyboard": [
            [{"text": "👤 یوزر", "callback_data": "menu_user"}],
            [{"text": "🥤🏭 کارخانه نوشابه", "callback_data": "menu_soda"}],
            [{"text": "💬 شروع چت با AI", "callback_data": "menu_chat"}]
        ]
    }

# دکمه برگشت
def back_button(where="main"):
    return {
        "inline_keyboard": [
            [{"text": "⏪️ برگشت", "callback_data": f"back_{where}"}]
        ]
    }

# کیبورد زبان‌ها
def lang_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "🇮🇷 فارسی", "callback_data": "lang_farsi"},
             {"text": "🇬🇧 English", "callback_data": "lang_english"}],
            [{"text": "🇮🇹 Italiano", "callback_data": "lang_italy"},
             {"text": "🇲🇫 Français", "callback_data": "lang_france"}],
            [{"text": "⏪️ برگشت", "callback_data": "back_user"}]
        ]
    }

# کیبورد چت
def chat_keyboard():
    return {
        "inline_keyboard": [
            [{"text": "🌐 تغییر زبان", "callback_data": "chat_lang"}],
            [{"text": "⏪️ برگشت به منو", "callback_data": "back_main"}]
        ]
    }

print("🤖 ربات زیرو روشن شد!")

offset = 0
users = load_users()
user_states = {}  # وضعیت کاربر: main, waiting_name, chatting

while True:
    try:
        updates = get_updates(offset)
        
        if updates.get("result"):
            for update in updates["result"]:
                offset = update["update_id"] + 1
                
                # پیام متنی
                if "message" in update:
                    chat_id = str(update["message"]["chat"]["id"])
                    text = update["message"].get("text", "")
                    first_name = update["message"]["chat"].get("first_name", "کاربر")
                    
                    # ایجاد کاربر جدید
                    if chat_id not in users:
                        users[chat_id] = {
                            "username": None,
                            "soda": 3,
                            "last_soda": 0,
                            "lang": "farsi",
                            "history": []
                        }
                        user_states[chat_id] = "main"
                    
                    user = users[chat_id]
                    
                    # /start
                    if text == "/start":
                        user_states[chat_id] = "main"
                        if user["username"]:
                            msg = f"""سلام {user['username']}، خیلی خیلی خوش اومدی به زیرو جی پی تی ✅️

حالت‌های فعال = Zero-GPT 1.0 🧠👨‍💻

ورژن = 1.0"""
                        else:
                            msg = """سلام، خیلی خیلی خوش اومدی به زیرو جی پی تی ✅️

حالت‌های فعال = Zero-GPT 1.0 🧠👨‍💻

ورژن = 1.0

⚠️ لطفاً اول از دکمه 👤 یوزر اسم خودت رو تنظیم کن!"""
                        
                        send_message(chat_id, msg, main_menu())
                    
                    # حالت انتظار برای نام
                    elif user_states.get(chat_id) == "waiting_name":
                        # بررسی استیکر
                        if update["message"].get("sticker"):
                            send_message(chat_id, "🚫 استفاده از استیکر ممنوع میباشد!\nلطفاً یه اسم متنی بفرست:", back_button("main"))
                        # بررسی طول نام
                        elif 3 <= len(text) <= 6:
                            users[chat_id]["username"] = text
                            save_users(users)
                            user_states[chat_id] = "main"
                            
                            msg = f"""✅ نام با موفقیت تنظیم شد!

Username 🆔️ : {text}
-------------------------------
Soda bag 🎒 : {user['soda']} 🥤"""
                            
                            send_message(chat_id, msg, main_menu())
                        else:
                            send_message(chat_id, "🚫 نام باید حداقل ۳ حرف و حداکثر ۶ حرف باشه!\nدوباره بفرست:", back_button("main"))
                    
                    # حالت چت
                    elif user_states.get(chat_id) == "chatting":
                        if user["username"]:
                            reply = ask_ai(text, user["lang"])
                            users[chat_id]["history"].append(f"👤 {user['username']}: {text}")
                            users[chat_id]["history"].append(f"👾 زیرو: {reply}")
                            save_users(users)
                            send_message(chat_id, f"👾 زیرو: {reply}", chat_keyboard())
                        else:
                            send_message(chat_id, "⚠️ اول باید اسمت رو تنظیم کنی!", main_menu())
                    
                    # منوی اصلی
                    else:
                        send_message(chat_id, "از دکمه‌های زیر استفاده کن:", main_menu())
                
                # کلیک روی دکمه‌ها (Callback)
                elif "callback_query" in update:
                    callback = update["callback_query"]
                    chat_id = str(callback["message"]["chat"]["id"])
                    data = callback["data"]
                    message_id = callback["message"]["message_id"]
                    
                    # ایجاد کاربر جدید اگه نیست
                    if chat_id not in users:
                        users[chat_id] = {
                            "username": None,
                            "soda": 3,
                            "last_soda": 0,
                            "lang": "farsi",
                            "history": []
                        }
                    
                    user = users[chat_id]
                    
                    # === منوی یوزر ===
                    if data == "menu_user":
                        user_states[chat_id] = "waiting_name"
                        if user["username"]:
                            msg = f"""👤 پروفایل شما:

Username 🆔️ : {user['username']}
-------------------------------
Soda bag 🎒 : {user['soda']} 🥤

برای تغییر نام، یه اسم جدید بفرست:"""
                        else:
                            msg = "👤 لطفاً یه اسم برای خودت انتخاب کن (۳ تا ۶ حرف):"
                        
                        send_message(chat_id, msg, back_button("main"))
                    
                    # === کارخانه نوشابه ===
                    elif data == "menu_soda":
                        current_time = time.time()
                        
                        if current_time - user["last_soda"] >= 86400:
                            user["soda"] += 3
                            user["last_soda"] = current_time
                            save_users(users)
                            answer_callback(callback["id"], "✅ ۳ نوشابه دریافت کردی!", True)
                            
                            send_message(chat_id, 
                                f"شما ۳ نوشابه رایگان دریافت کردید 🥤✅️\n\n"
                                f"🎒 موجودی فعلی: {user['soda']} 🥤",
                                main_menu()
                            )
                        else:
                            remaining = 86400 - (current_time - user["last_soda"])
                            h = int(remaining // 3600)
                            m = int((remaining % 3600) // 60)
                            answer_callback(callback["id"], "🚫 قبلاً گرفتی!", True)
                            
                            send_message(chat_id, 
                                f"قبلا گرفتی، ۲۴ ساعته است 🚫🥤\n"
                                f"⏰ {h} ساعت و {m} دقیقه دیگه بیا",
                                main_menu()
                            )
                    
                    # === شروع چت ===
                    elif data == "menu_chat":
                        if not user["username"]:
                            answer_callback(callback["id"], "⚠️ اول اسمت رو تنظیم کن!", True)
                            send_message(chat_id, "⚠️ لطفاً اول از منوی 👤 یوزر اسمت رو تنظیم کن!", main_menu())
                        else:
                            user_states[chat_id] = "chatting"
                            send_message(chat_id, 
                                f"💬 چت با زیرو شروع شد!\n👤 {user['username']}، بپرس تا جواب بدم...",
                                chat_keyboard()
                            )
                    
                    # === تغییر زبان در چت ===
                    elif data == "chat_lang":
                        send_message(chat_id, "🌐 زبان مورد نظر رو انتخاب کن:", lang_keyboard())
                    
                    # === انتخاب زبان ===
                    elif data.startswith("lang_"):
                        lang = data.replace("lang_", "")
                        lang_names = {"farsi": "🇮🇷 فارسی", "english": "🇬🇧 English", "italy": "🇮🇹 Italiano", "france": "🇲🇫 Français"}
                        user["lang"] = lang
                        save_users(users)
                        answer_callback(callback["id"], f"✅ زبان به {lang_names[lang]} تغییر کرد!")
                        send_message(chat_id, f"✅ زبان به {lang_names[lang]} تغییر کرد", chat_keyboard())
                    
                    # === دکمه‌های برگشت ===
                    elif data == "back_main":
                        user_states[chat_id] = "main"
                        send_message(chat_id, "🏠 منوی اصلی:", main_menu())
                    
                    elif data == "back_user":
                        user_states[chat_id] = "waiting_name"
                        if user["username"]:
                            msg = f"👤 پروفایل:\n\nUsername 🆔️ : {user['username']}\n-------------------------------\nSoda bag 🎒 : {user['soda']} 🥤"
                        else:
                            msg = "👤 اسمت رو انتخاب کن:"
                        send_message(chat_id, msg, back_button("main"))
                    
                    elif data == "back_main":
                        user_states[chat_id] = "main"
                        send_message(chat_id, "🏠 منوی اصلی:", main_menu())
        
        time.sleep(1)
        
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(5)