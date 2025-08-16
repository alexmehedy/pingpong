import requests
import time
from telegram import Bot, Update
from telegram.ext import Updater, CommandHandler, CallbackContext

# Configuration
BOT_TOKEN = "8014477288:AAGgVLpZQNasqiHOMvq5_KSa_wl7oDILNYw"
SERVER_URL = "http://173.231.55.154"  # Replace with your server
CHECK_INTERVAL = 300  # 5 minutes (in seconds)
TIMEOUT = 10  # Seconds before timeout

# Store subscribed users (in a real app, use a database)
subscribed_users = set()

def start(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    subscribed_users.add(user_id)
    update.message.reply_text("✅ You are now subscribed to server status alerts!")

def stop(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    if user_id in subscribed_users:
        subscribed_users.remove(user_id)
        update.message.reply_text("❌ You have unsubscribed from alerts.")
    else:
        update.message.reply_text("⚠️ You were not subscribed.")

def check_server_status():
    try:
        response = requests.get(SERVER_URL, timeout=TIMEOUT)
        return response.status_code == 200
    except:
        return False

def alert_users(context: CallbackContext):
    if not check_server_status():
        bot = context.bot
        for user_id in subscribed_users:
            try:
                bot.send_message(chat_id=user_id, text="🚨 **SERVER DOWN!** 🚨\nThe server is not responding!")
            except Exception as e:
                print(f"Failed to alert user {user_id}: {e}")

def main():
    updater = Updater(BOT_TOKEN)
    dispatcher = updater.dispatcher

    # Commands
    dispatcher.add_handler(CommandHandler("start", start))
    dispatcher.add_handler(CommandHandler("stop", stop))

    # Check server every X seconds
    job_queue = updater.job_queue
    job_queue.run_repeating(alert_users, interval=CHECK_INTERVAL, first=0)

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()