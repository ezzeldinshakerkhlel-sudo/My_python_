import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, CallbackQueryHandler

# رابط صفحة تليجراف (Mini App)
WEB_APP_URL = "https://telegra.ph/%F0%9D%94%BB%F0%9D%95%9A%F0%9D%95%98%F0%9D%95%9A%F0%9D%95%A5%F0%9D%95%92%F0%9D%95%9D-%F0%9D%94%B8%F0%9D%95%95%F0%9D%95%A7%F0%9D%95%96%F0%9D%95%A3%F0%9D%95%A5%F0%9D%95%9A%F0%9D%95%A4%F0%9D%95%9F%F0%9D%95%98-08-10"

# رابط قناتك الرسمية المحدث
CHANNEL_URL = "https://t.me/DigitalAdvertising2026_EG"

def init_db():
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            balance REAL DEFAULT 0.0,
            points INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

def add_user(user_id, username):
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    user = cursor.fetchone()
    if not user:
        cursor.execute("INSERT INTO users (user_id, username, balance, points) VALUES (?, ?, 0.0, 10)", (user_id, username))
        conn.commit()
    conn.close()

def get_user_data(user_id):
    conn = sqlite3.connect("bot_database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT balance, points FROM users WHERE user_id = ?", (user_id,))
    data = cursor.fetchone()
    conn.close()
    return data

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.username)
    
    keyboard = [
        [InlineKeyboardButton("📢 انضم لقناتنا الرسمية (مهم إجباري)", url=CHANNEL_URL)],
        [InlineKeyboardButton("📺 تصفح المهام والإعلانات", web_app=WebAppInfo(url=WEB_APP_URL))],
        [InlineKeyboardButton("💰 رصيدي ونقاطي", callback_data="my_balance")],
        [InlineKeyboardButton("💳 طلب سحب الأرباح", callback_data="withdraw")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        f"أهلاً بك يا {user.first_name} في بوت **Digital Advertising** 🐧📱\n\n"
        "🎁 لقد حصلت على **10 نقاط ترحيبية** في رصيدك!\n"
        "للبدء في تجميع المزيد وسحب الأرباح، اشترك أولاً في قناتنا الرسمية ثم تصفح المهام:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    
    if query.data == "my_balance":
        balance, points = get_user_data(user_id)
        await query.edit_message_text(
            f"📊 **حسابك الشخصي:**\n\n"
            f"💎 النقاط: `{points} نقطة`\n"
            f"💵 الرصيد المتاح: `${balance}`\n\n"
            "اشترك في القناة وتابع المهام لزيادة رصيدك!",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع للقائمة الرئيسية", callback_data="back_home")]])
        )
        
    elif query.data == "withdraw":
        balance, points = get_user_data(user_id)
        await query.edit_message_text(
            f"💳 **سحب الأرباح:**\n\n"
            f"رصيدك الحالي هو: `${balance}`\n"
            "الحد الأدنى للسحب هو 5$ أو ما يعادلها عبر فودافون كاش.\n"
            "تأكد من اشتراكك في القناة أولاً لتتمكن من السحب.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع للقائمة الرئيسية", callback_data="back_home")]])
        )
        
    elif query.data == "back_home":
        keyboard = [
            [InlineKeyboardButton("📢 انضم لقناتنا الرسمية (مهم إجباري)", url=CHANNEL_URL)],
            [InlineKeyboardButton("📺 تصفح المهام والإعلانات", web_app=WebAppInfo(url=WEB_APP_URL))],
            [InlineKeyboardButton("💰 رصيدي ونقاطي", callback_data="my_balance")],
            [InlineKeyboardButton("💳 طلب سحب الأرباح", callback_data="withdraw")]
        ]
        await query.edit_message_text(
            "أهلاً بك مرة أخرى في القائمة الرئيسية:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

if __name__ == '__main__':
    init_db()
    
    # التوكن الخاص بك مُضاف هنا مسبقاً
    TOKEN = "8857478810:AAFnhBQAk-IqetBxEkMWwWDVhSLTDtbf-UQ"
    
    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))

    print("بوت تجميع المتابعين والأرباح يعمل بنجاح...")
    application.run_polling()
