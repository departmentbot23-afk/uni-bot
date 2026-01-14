import logging
import json
import os
from datetime import datetime
from threading import Thread
from http.server import HTTPServer, BaseHTTPRequestHandler

# Telegram Imports
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ==============================================================================
# 🔐 CONFIGURATION
# ==============================================================================
ACCESS_PASSWORD = "mightyle23" 
BOT_TOKEN = "8438696675:AAErmYYJGMPBn360M5M00L81l40VD5kNKD0"

# List of Admins
ADMIN_IDS = [5166100681] 

USERS_FILE = "users.json"
NOTICES_FILE = "notices.json"

# ==============================================================================
# 🔌 KEEP-ALIVE SERVER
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
        "routine": "https://drive.google.com/drive/folders/1nmeK2_O_exuHEXk6voCh-bGMiqagdRRX?usp=drive_link",
        "syllabus": "https://drive.google.com/drive/folders/1PjDLteqI7gXY-t7h17PJb6eEnhyvkCaJ?usp=drive_link",
        "notes": "https://drive.google.com/drive/folders/1xXNyV2k9UDGKhORuQaZs-wr59CGg8L_g?usp=drive_link",
        "books": "https://drive.google.com/drive/folders/1Kq3GTzWn5v4S3yvNw47hJiXX4EnLS7EH?usp=drive_link",
        "lectures": {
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
                "Ch 2120": {"name": "Sessional on Ch 2119", "link": "https://drive.google.com/drive/folders/1SJuEZutCwKVvFG4EDE3pEeA5rsbkRt03?usp=drive_link"},
                "LE 2102": {"name": "Sessional on LE 2101", "link": "https://drive.google.com/drive/folders/1f8rbUZOlPFLADIevTNXUapCS7dKu1CCw?usp=drive_link"},
                "LES 2100": {"name": "Design & Pattern Making Practices", "link": "https://drive.google.com/drive/folders/1QDFD-ov3KrJbWHZiBnQTi2ZDjRTil4nU?usp=drive_link"},
                "ME 2120": {"name": "Sessional on ME 2119", "link": "https://drive.google.com/drive/folders/1AeVEsq9QZSOi851BculwgHdqz4ojJCHA?usp=drive_link"},
            },
        }
    },
}

# ==============================================================================
# 💾 DATA MANAGEMENT
# ==============================================================================
def load_json(filename):
    if not os.path.exists(filename): return []
    try:
        with open(filename, "r") as f: return json.load(f)
    except: return []

def save_json(filename, data):
    with open(filename, "w") as f: json.dump(data, f)

def add_user(user_id):
    users = set(load_json(USERS_FILE))
    if user_id not in users:
        users.add(user_id)
        save_json(USERS_FILE, list(users))

def get_users(): return load_json(USERS_FILE)

def add_notice(msg_type, content, caption=""):
    notices = load_json(NOTICES_FILE)
    date_str = datetime.now().strftime("%d-%b %I:%M %p")
    
    new_notice = {
        "date": date_str, 
        "type": msg_type, 
        "content": content, 
        "caption": caption
    }
    
    notices.insert(0, new_notice)
    save_json(NOTICES_FILE, notices[:15])

def get_notices(): return load_json(NOTICES_FILE)

def is_authorized(user_id):
    if user_id in ADMIN_IDS: return True
    users = load_json(USERS_FILE)
    return user_id in users

async def safe_answer(query):
    try:
        await query.answer()
    except: pass

# ==============================================================================
# 🔘 MENUS
# ==============================================================================
def home_keyboard(user_id):
    keyboard = [
        [InlineKeyboardButton(sem, callback_data=f"SEM|{sem}")]
        for sem in ACADEMIC_DATA.keys()
    ]
    keyboard.extend([
        [InlineKeyboardButton("📢 Notices", callback_data="NOTICE")],
        [InlineKeyboardButton("ℹ️ Help", callback_data="HELP"),
         InlineKeyboardButton("👨‍💻 About", callback_data="ABOUT")],
    ])
    
    if user_id in ADMIN_IDS:
        keyboard.append([InlineKeyboardButton("✍️ Post Notice (Admin)", callback_data="ADMIN_POST")])
    return InlineKeyboardMarkup(keyboard)

# ==============================================================================
# ⚙️ SETUP MENU BUTTON
# ==============================================================================
async def post_init(application: Application):
    bot_commands = [
        BotCommand("start", "🏠 Home Menu"),
        BotCommand("help", "ℹ️ How to use"),
        BotCommand("about", "👨‍💻 Developer Info"),
    ]
    await application.bot.set_my_commands(bot_commands)

# ==============================================================================
# 🎮 INPUT & COMMAND HANDLERS
# ==============================================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data['awaiting_notice'] = False
    
    if is_authorized(user_id):
        await update.message.reply_text("🏠 *Welcome Back!*", reply_markup=home_keyboard(user_id), parse_mode="Markdown")
    else:
        await update.message.reply_text("🔒 *Private Bot*\nEnter Password:", parse_mode="Markdown")

# --- NEW: Added Handlers for /help and /about ---
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ℹ️ *How to Use*\n\n"
        "1. Select your Semester.\n"
        "2. Choose a Category (Theory/Sessional).\n"
        "3. Get the Google Drive link.",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Home", callback_data="HOME")]]),
        parse_mode="Markdown"
    )

async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👨‍💻 *About*\n"
        "Official bot of LE2k23\n"
        "Developed by Rupom Hossain Niyaz",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Home", callback_data="HOME")]]),
        parse_mode="Markdown"
    )

async def handle_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id in ADMIN_IDS and context.user_data.get('awaiting_notice'):
        users = get_users()
        sent_count = 0
        status_msg = await update.message.reply_text("⏳ Broadcasting...")

        if update.message.photo:
            msg_type = "photo"
            content = update.message.photo[-1].file_id 
            caption = update.message.caption or ""
            formatted_caption = f"📢 *Notice*\n\n{caption}"
        elif update.message.document:
            msg_type = "document"
            content = update.message.document.file_id
            caption = update.message.caption or ""
            formatted_caption = f"📢 *Notice*\n\n{caption}"
        elif update.message.text:
            msg_type = "text"
            content = update.message.text
            caption = content
            formatted_caption = f"📢 *Notice*\n\n{content}"
        else:
            await update.message.reply_text("❌ Unsupported media type.")
            return

        add_notice(msg_type, content, caption)

        for uid in users:
            try:
                if msg_type == "text":
                    await context.bot.send_message(uid, formatted_caption, parse_mode="Markdown")
                elif msg_type == "photo":
                    await context.bot.send_photo(uid, photo=content, caption=formatted_caption, parse_mode="Markdown")
                elif msg_type == "document":
                    await context.bot.send_document(uid, document=content, caption=formatted_caption, parse_mode="Markdown")
                sent_count += 1
            except:
                pass 

        context.user_data['awaiting_notice'] = False
        await context.bot.edit_message_text(chat_id=user_id, message_id=status_msg.message_id, 
                                            text=f"✅ **Sent to {sent_count} users.**")
        await update.message.reply_text("🏠 Home:", reply_markup=home_keyboard(user_id))
        return

    # PASSWORD CHECK
    if not is_authorized(user_id):
        if update.message.text and update.message.text.strip() == ACCESS_PASSWORD:
            add_user(user_id)
            await update.message.reply_text("✅ *Accepted!*", reply_markup=home_keyboard(user_id), parse_mode="Markdown")
        else:
            await update.message.reply_text("❌ *Wrong Password.*")
        return

# ==============================================================================
# 🔄 MENU NAVIGATION
# ==============================================================================
async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = update.effective_user.id
    
    if not is_authorized(user_id):
        await safe_answer(query)
        await query.message.reply_text("⛔ Password required.")
        return

    await safe_answer(query)
    data = query.data.split("|")
    action = data[0]

    if action == "ADMIN_POST":
        if user_id not in ADMIN_IDS: return
        context.user_data['awaiting_notice'] = True
        await query.edit_message_text(
            "✍️ **Send your Notice now.**\n\n"
            "You can send:\n📝 Text\n📷 Image (with caption)\nfp📄 PDF File (with caption)\n\n"
            "_(Type /start to cancel)_", parse_mode="Markdown")

    elif action == "HOME":
        context.user_data['awaiting_notice'] = False
        await query.edit_message_text("🏠 *Home* Select Semester:", reply_markup=home_keyboard(user_id), parse_mode="Markdown")

    elif action == "NOTICE":
        notices = get_notices()
        text = "📢 *Recent Notices*\n\n"
        if not notices: text += "No notices yet."
        
        for n in notices[:15]:
            icon = "📝"
            if n['type'] == 'photo': icon = "📷 [Image]"
            if n['type'] == 'document': icon = "📄 [PDF]"
            
            display_text = n['caption'] if n['caption'] else "Attachment"
            text += f"🗓 *{n['date']}* {icon}\n{display_text}\n━━━━━━━━━━━━\n"
            
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Home", callback_data="HOME")]]), parse_mode="Markdown")

    elif action == "HELP":
        await query.edit_message_text("ℹ️ *Help*\nSelect Semester > Category > Get Link.", reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠", callback_data="HOME")]]))

    elif action == "ABOUT":
        await query.edit_message_text(
            "👨‍💻 *About*\n"
            "Official bot of LE2k23\n"
            "Developed by Rupom Hossain Niyaz", 
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠", callback_data="HOME")]]),
            parse_mode="Markdown"
        )

    elif action == "SEM":
        sem = data[1]
        context.user_data["semester"] = sem
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("📅 Routine", callback_data=f"LINK|routine|{sem}"), InlineKeyboardButton("📄 Syllabus", callback_data=f"LINK|syllabus|{sem}")],
            [InlineKeyboardButton("🎓 Class Lectures", callback_data=f"MENU|lectures|{sem}")],
            [InlineKeyboardButton("📝 Hand Notes", callback_data=f"LINK|notes|{sem}"), InlineKeyboardButton("📚 Books", callback_data=f"LINK|books|{sem}")],
            [InlineKeyboardButton("🏠 Home", callback_data="HOME")]
        ])
        await query.edit_message_text(f"📂 *{sem} Selected*", reply_markup=markup, parse_mode="Markdown")

    elif action == "LINK":
        cat, sem = data[1], data[2]
        link = ACADEMIC_DATA.get(sem, {}).get(cat, "N/A")
        await query.edit_message_text(
            f"🔗 <b>{cat.capitalize()}</b>\n{link}", 
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("⬅ Back", callback_data=f"SEM|{sem}")]]), 
            parse_mode="HTML" 
        )

    elif action == "MENU":
        sem = data[2]
        markup = InlineKeyboardMarkup([[InlineKeyboardButton("📖 Theory", callback_data="TYPE|Theory"), InlineKeyboardButton("🧪 Sessional", callback_data="TYPE|Sessional")], [InlineKeyboardButton("⬅ Back", callback_data=f"SEM|{sem}")]])
        await query.edit_message_text(f"🎓 *Lectures ({sem})*", reply_markup=markup, parse_mode="Markdown")

    elif action == "TYPE":
        ctype = data[1]
        sem = context.user_data["semester"]
        context.user_data["type"] = ctype
        courses = ACADEMIC_DATA[sem]["lectures"][ctype]
        kb = [[InlineKeyboardButton(f"{c}: {i['name']}", callback_data=f"COURSE|{c}")] for c, i in courses.items()]
        kb.append([InlineKeyboardButton("⬅ Back", callback_data=f"MENU|lectures|{sem}")])
        await query.edit_message_text(f"📂 *{ctype} Courses*", reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")

    elif action == "COURSE":
        code = data[1]
        sem, ctype = context.user_data["semester"], context.user_data["type"]
        cdata = ACADEMIC_DATA[sem]["lectures"][ctype][code]
        
        keyboard_buttons = []
        
        if ctype == "Theory":
            for p, l in cdata["parts"].items():
                keyboard_buttons.append([InlineKeyboardButton(p, url=l)])
        else:
            keyboard_buttons.append([InlineKeyboardButton("📂 Drive", url=cdata["link"])])
            
        keyboard_buttons.append([InlineKeyboardButton("⬅ Back", callback_data=f"TYPE|{ctype}")])
        
        markup = InlineKeyboardMarkup(keyboard_buttons)
        
        await query.edit_message_text(f"📘 *{code}*\n_{cdata['name']}_", reply_markup=markup, parse_mode="Markdown")

# ==============================================================================
# 🚀 MAIN
# ==============================================================================
def main():
    keep_alive()
    app = ApplicationBuilder().token(BOT_TOKEN).post_init(post_init).build()
    
    app.add_handler(CommandHandler("start", start))
    
    # --- ADDED: Handlers for Help and About text commands ---
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    
    app.add_handler(CallbackQueryHandler(callback_handler))
    app.add_handler(MessageHandler((filters.TEXT | filters.PHOTO | filters.Document.ALL) & (~filters.COMMAND), handle_input))
    
    print("🤖 Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
