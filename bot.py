import logging
import json
import os
from threading import Thread
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ==============================================================================
# 🔐 PRIVACY CONFIGURATION (EDIT THIS)
# ==============================================================================
ACCESS_PASSWORD = "mightyle23"  # <--- SET YOUR PASSWORD HERE
BOT_TOKEN = "8438696675:AAErmYYJGMPBn360M5M00L81l40VD5kNKD0"
ADMIN_ID = 5166100681
USERS_FILE = "users.json"

# ==============================================================================
# 🔌 KEEP-ALIVE SERVER (FOR RENDER)
# ==============================================================================
class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def start_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), SimpleHandler)
    server.serve_forever()

def keep_alive():
    t = Thread(target=start_server)
    t.daemon = True
    t.start()

# ==============================================================================
# 📚 ACADEMIC DATA
# ==============================================================================
ACADEMIC_DATA = {
    "2-1": {
        "Theory": {
            "Ch 2119": {
                "name": "Physical Chemistry",
                "parts": {
                    "Part A": "https://drive.google.com/drive/folders/13gme9EonY00dAH4ZgMVSzV1Y2tS8J1wu?usp=drive_link",
                    "Part B": "https://drive.google.com/drive/folders/1_Qck7NVHFyQC0CIoeYn8tuAd92MjqBQu?usp=sharing",
                },
            },
            "Hum 2119": {
                "name": "Accounting and Industrial Law",
                "parts": {
                    "Part A": "https://drive.google.com/drive/folders/1SQxC5--nQ4HjtH5Fg8fxFb0GNkk5QhxQ?usp=sharing",
                    "Part B": "https://drive.google.com/drive/folders/1Jxh3Mk1N8CJEsKBNt8GiUqEOqj9LhBme?usp=drive_link",
                },
            },
            "LE 2101": {
                "name": "Leather Manufacturing Technology II",
                "parts": {
                    "Part A": "https://drive.google.com/drive/folders/1-ibjGq13lGI9KdYkmP7idP8wQrhWiy5d?usp=drive_link",
                    "Part B": "https://drive.google.com/drive/folders/1M7YHGLJeggAd2-l5ot3gnRuKC7IrlVrl?usp=drive_link",
                },
            },
            "Math 2119": {
                "name": "Mathematics III",
                "parts": {
                    "Part A": "https://drive.google.com/drive/folders/1S0veZK4FR2fQ3Zp1IXO8PAIY9g_-lAOc?usp=drive_link",
                    "Part B": "https://drive.google.com/drive/folders/1KInOEnVfio_JI3HCIAJUWbQrbf9-WgG9?usp=drive_link",
                },
            },
            "ME 2119": {
                "name": "Basic Mechanical Engineering",
                "parts": {
                    "Part A": "https://drive.google.com/drive/folders/1WUxrpB74A2nxEn8Mx9TS9kdIQVMPgEw8?usp=drive_link",
                    "Part B": "https://drive.google.com/drive/folders/1McrAKb7XmA1qmwvrv1u8nvrSoBs4CiNz?usp=drive_link",
                },
            },
        },
        "Sessional": {
            "Ch 2120": {
                "name": "Sessional on Ch 2119",
                "link": "https://drive.google.com/drive/folders/1SJuEZutCwKVvFG4EDE3pEeA5rsbkRt03?usp=drive_link",
            },
            "LE 2102": {
                "name": "Sessional on LE 2101",
                "link": "https://drive.google.com/drive/folders/1f8rbUZOlPFLADIevTNXUapCS7dKu1CCw?usp=drive_link",
            },
            "LES 2100": {
                "name": "Design & Pattern Making Practices",
                "link": "https://drive.google.com/drive/folders/1QDFD-ov3KrJbWHZiBnQTi2ZDjRTil4nU?usp=drive_link",
            },
            "ME 2120": {
                "name": "Sessional on ME 2119",
                "link": "https://drive.google.com/drive/folders/1AeVEsq9QZSOi851BculwgHdqz4ojJCHA?usp=drive_link",
            },
        },
    },
}

# ==============================================================================
# 💾 USER STORAGE & AUTH HELPERS
# ==============================================================================
def load_users():
    if not os.path.exists(USERS_FILE):
        return set()
    with open(USERS_FILE, "r") as f:
        return set(json.load(f))

def save_user(user_id):
    users = load_users()
    if user_id not in users:
        users.add(user_id)
        with open(USERS_FILE, "w") as f:
            json.dump(list(users), f)

def is_authorized(user_id):
    # Admin is always authorized
    if user_id == ADMIN_ID:
        return True
    users = load_users()
    return user_id in users

async def safe_answer(query):
    try:
        await query.answer()
    except Exception:
        pass

# ==============================================================================
# 🔘 MENUS
# ==============================================================================
def home_keyboard():
    keyboard = [
        [InlineKeyboardButton(sem, callback_data=f"SEM|{sem}")]
        for sem in ACADEMIC_DATA.keys()
    ]
    keyboard.extend([
        [InlineKeyboardButton("📢 Notices", callback_data="NOTICE")],
        [
            InlineKeyboardButton("ℹ️ Help", callback_data="HELP"),
            InlineKeyboardButton("👨‍💻 About", callback_data="ABOUT"),
        ],
    ])
    return InlineKeyboardMarkup(keyboard)

# ==============================================================================
# 🎮 COMMANDS & LOGIC
# ==============================================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    # Check if user is already authorized
    if is_authorized(user_id):
        await update.message.reply_text(
            "🏠 *Welcome Back!* Select your semester 👇",
            reply_markup=home_keyboard(),
            parse_mode="Markdown",
        )
    else:
        # If not authorized, ask for password
        await update.message.reply_text(
            "🔒 *This bot is Private.*\n\n"
            "Please enter the **Class Password** to access notes.",
            parse_mode="Markdown"
        )

async def handle_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text.strip() # Remove spaces

    # If already verified, ignore text (or handle as normal chat)
    if is_authorized(user_id):
        return

    # Check Password
    if text == ACCESS_PASSWORD:
        save_user(user_id)
        await update.message.reply_text(
            "✅ *Password Accepted!*\n\nYou now have full access.",
            reply_markup=home_keyboard(),
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("❌ *Wrong Password.* Try again.", parse_mode="Markdown")

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ You are not authorized.")
        return

    if not context.args:
        await update.message.reply_text("Usage: /broadcast your message")
        return

    message = "📢 *Academic Notice*\n\n" + " ".join(context.args)
    users = load_users()

    for uid in users:
        try:
            await context.bot.send_message(uid, message, parse_mode="Markdown")
        except Exception:
            pass

    await update.message.reply_text("✅ Notice sent successfully.")

# ==============================================================================
# 🔄 MENU NAVIGATION
# ==============================================================================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = update.effective_user.id
    
    # Security check: If they somehow click a button without password
    if not is_authorized(user_id):
        await safe_answer(query)
        await query.message.reply_text("⛔ Please enter the password first.")
        return

    await safe_answer(query)
    data = query.data.split("|")

    # HOME
    if query.data == "HOME":
        context.user_data.clear()
        await query.edit_message_text(
            "🏠 *Academic Bot Home*\n\nSelect your semester:",
            reply_markup=home_keyboard(),
            parse_mode="Markdown",
        )

    # HELP
    elif query.data == "HELP":
        await query.edit_message_text(
            "ℹ️ *How to Use*\n\n"
            "1️⃣ Select Semester\n"
            "2️⃣ Choose Theory or Sessional\n"
            "3️⃣ Select Course\n"
            "4️⃣ Open Notes\n\n"
            "📢 Notices are sent automatically",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Home", callback_data="HOME")]]),
            parse_mode="Markdown",
        )

    # NOTICE
    elif query.data == "NOTICE":
        await query.edit_message_text(
            "📢 *Notices*\n\nAll academic notices will be sent here.\nMake sure you pressed /start.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Home", callback_data="HOME")]]),
            parse_mode="Markdown",
        )

    # ABOUT
    elif query.data == "ABOUT":
        await query.edit_message_text(
            "👨‍💻 *About*\n\nDeveloped by Rupom Hossain Niyaz",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Home", callback_data="HOME")]]),
            parse_mode="Markdown",
        )

    # SEMESTER SELECTION
    elif data[0] == "SEM":
        sem = data[1]
        context.user_data["semester"] = sem
        keyboard = [
            [
                InlineKeyboardButton("📘 Theory", callback_data="TYPE|Theory"),
                InlineKeyboardButton("🧪 Sessional", callback_data="TYPE|Sessional"),
            ],
            [InlineKeyboardButton("🏠 Home", callback_data="HOME")],
        ]
        await query.edit_message_text(
            f"🎓 *Semester {sem}*\nSelect course type:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )

    # TYPE SELECTION
    elif data[0] == "TYPE":
        ctype = data[1]
        sem = context.user_data["semester"]
        context.user_data["type"] = ctype
        keyboard = [
            [InlineKeyboardButton(f"{code} – {info['name']}", callback_data=f"COURSE|{code}")]
            for code, info in ACADEMIC_DATA[sem][ctype].items()
        ]
        keyboard.append([InlineKeyboardButton("⬅ Back", callback_data=f"SEM|{sem}")])
        await query.edit_message_text(
            f"📂 *{ctype} Courses*",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )

    # COURSE SELECTION
    elif data[0] == "COURSE":
        code = data[1]
        sem = context.user_data["semester"]
        ctype = context.user_data["type"]
        course = ACADEMIC_DATA[sem][ctype][code]
        keyboard = []

        if ctype == "Theory":
            for part, link in course["parts"].items():
                keyboard.append([InlineKeyboardButton(part, url=link)])
        else:
            keyboard.append([InlineKeyboardButton("📁 Open Drive Folder", url=course["link"])])

        keyboard.append([InlineKeyboardButton("🏠 Home", callback_data="HOME")])
        await query.edit_message_text(
            f"📘 *{code} – {course['name']}*",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )

# ==============================================================================
# 🚀 MAIN EXECUTION
# ==============================================================================
def main():
    keep_alive()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    
    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CallbackQueryHandler(callback_handler))
    
    # NEW: Handle Passwords
    # This filters for TEXT messages that are NOT commands
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_password))

    print("🤖 Academic Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
