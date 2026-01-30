import logging
import secrets
import string
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# --- SETTINGS ---
TOKEN = "8593077730:AAGftDNJDJq25cAh90ay-lMbhNOVhXyvKC8"
ADMIN_ID = 7296874227

# In-memory data storage (Data will be lost if the bot is restarted)
keys_data = {}

# --- KEY GENERATOR (LEVIACC-XXXX-XXXX-XXXX) ---
def generate_levi_key():
    # Generates 4 random characters for each block
    def get_block():
        return ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    
    # Prefix is always LEVIACC, followed by 3 random blocks
    return f"LEVIACC-{get_block()}-{get_block()}-{get_block()}"

# --- COMMANDS ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 **Levi Acc Bot is Active!**\n\n"
        "To redeem your account, use: `/redeem KEY`", 
        parse_mode="Markdown"
    )

# Usage: /create <count> <account1> <account2> ...
async def create(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Only the user with the specified ADMIN_ID can use this command
    if update.effective_user.id != ADMIN_ID:
        return

    args = context.args
    if len(args) < 2:
        await update.message.reply_text(
            "❌ **Invalid Usage!**\n"
            "Example: `/create 2 mail1:pass1 mail2:pass2`", 
            parse_mode="Markdown"
        )
        return

    try:
        count = int(args[0]) 
    except ValueError:
        await update.message.reply_text("❌ Please enter a valid number for the count.")
        return
    
    accounts = args[1:] 

    if len(accounts) < count:
        await update.message.reply_text(
            f"⚠️ **Error:** You requested {count} keys but only provided {len(accounts)} accounts."
        )
        return

    created_keys = []
    for i in range(count):
        new_key = generate_levi_key()
        keys_data[new_key] = accounts[i]
        created_keys.append(f"`{new_key}`")
    
    response = "✅ **LEVIACC Keys Created Successfully:**\n\n" + "\n".join(created_keys)
    await update.message.reply_text(response, parse_mode="Markdown")

async def redeem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Please provide a key. Example: `/redeem LEVIACC-XXXX...`", 
            parse_mode="Markdown"
        )
        return

    # Convert input to uppercase to avoid case-sensitivity issues
    user_key = context.args[0].upper()
    
    if user_key in keys_data:
        account_info = keys_data[user_key]
        del keys_data[user_key] # Remove key after successful use
        await update.message.reply_text(
            f"🎉 **Success! Your account details:**\n\n`{account_info}`", 
            parse_mode="Markdown"
        )
    else:
        await update.message.reply_text("❌ **Invalid or already used key!**")

# --- MAIN LOOP ---
if __name__ == '__main__':
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("create", create))
    application.add_handler(CommandHandler("redeem", redeem))
    
    print("Bot started... Admin: 7296874227")
    application.run_polling()
