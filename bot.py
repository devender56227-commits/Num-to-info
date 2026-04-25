import requests
import json
import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ========== CONFIGURATION ==========
BOT_TOKEN = "8632044986:AAE16L2peFlNiuRD7_jbedLZisinCNJA3_s"  # 🔴 APNA TOKEN DAL
DEVELOPER = "@venom_xhere"
API_URL = "https://api.vectorxo.online/lookup"
API_KEY = "vectorxo"

app = Application.builder().token(BOT_TOKEN).build()

# ========== FETCH DETAILS (Multi-Level - 2 Levels Only) ==========
async def fetch_details(phone_number, visited=None, level=0):
    if visited is None:
        visited = set()
    
    # Sirf 2 levels (main + alternate)
    if level > 1:
        return None
    if phone_number in visited:
        return None
    
    visited.add(phone_number)
    
    try:
        url = f"{API_URL}?key={API_KEY}&mobile={phone_number}"
        response = requests.get(url, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            if data and isinstance(data, list) and len(data) > 0:
                details = data[0]
                alt_number = details.get('alt', 'N/A')
                
                result = {
                    "mobile": details.get('mobile', phone_number),
                    "name": details.get('name', 'N/A'),
                    "father_name": details.get('fname', 'N/A'),
                    "address": details.get('address', 'N/A'),
                    "alternate_number": alt_number,
                    "circle": details.get('circle', 'N/A'),
                    "aadhaar_number": details.get('id', 'N/A'),
                    "email": details.get('email', 'N/A')
                }
                
                # Fetch alternate number details (level 2)
                if alt_number and alt_number != 'N/A' and alt_number != 'NA' and alt_number != phone_number:
                    alt_details = await fetch_details(alt_number, visited, level + 1)
                    if alt_details:
                        result["alternate_details"] = alt_details
                
                return result
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

# ========== START COMMAND (Sirf User ID + Name) ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    first_name = update.effective_user.first_name
    
    msg = f"""
🔥 Welcome {first_name}!

🆔 Your ID: `{user_id}`

📌 /num 9896489638

👨‍💻 {DEVELOPER}
"""
    await update.message.reply_text(msg, parse_mode="Markdown")

# ========== LOOKUP COMMAND ==========
async def num(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("❌ Usage: /num 9896489638")
        return
    
    phone = context.args[0]
    if not phone.isdigit() or len(phone) != 10:
        await update.message.reply_text("❌ Invalid! Send 10-digit number.")
        return
    
    loading = await update.message.reply_text("🔍 Fetching details...")
    
    details = await fetch_details(phone)
    
    if not details:
        await loading.edit_text(f"❌ No details found for {phone}")
        return
    
    # Create JSON output (2 levels - main + alternate)
    final_json = {
        "primary_number": phone,
        "details": details
    }
    
    json_str = json.dumps(final_json, indent=2, ensure_ascii=False)
    msg = f"```json\n{json_str}\n```\n\n👨‍💻 {DEVELOPER}"
    
    await loading.delete()
    await update.message.reply_text(msg, parse_mode="Markdown")

# ========== UNKNOWN COMMAND HANDLER ==========
async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # CHUP rahega - koi reply nahi
    return

# ========== REGISTER HANDLERS ==========
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("num", num))
app.add_handler(MessageHandler(filters.COMMAND, unknown))

# ========== FLASK ==========
flask_app = Flask(__name__)

@flask_app.route('/')
def home():
    return "Bot running", 200

def run_flask():
    flask_app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 10000)))

threading.Thread(target=run_flask, daemon=True).start()

# ========== START ==========
if __name__ == "__main__":
    print("🔥 NUMBER INFO BOT STARTED!")
    print(f"👨‍💻 Developer: {DEVELOPER}")
    app.run_polling()