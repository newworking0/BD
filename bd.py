import telebot
import os
import time
import random
import threading
import logging
from telebot.apihelper import ApiTelegramException

# Configure logging
logging.basicConfig(level=logging.ERROR)

# Bot Token (recommended to use environment variable in production)
token = "7535476931:AAH1Q-tszGw87O463Izb73F17pt7YGTzOAM"
bot = telebot.TeleBot(token)

APPROVED_USERS_FILE = "approved_users.txt"
ALL_USERS_FILE = "all_users.txt"  # New file to track all users who start the bot
GROUPS_FILE = "groups.txt"
approved_users = []
approved_users_lock = threading.Lock()
all_users = set()
all_users_lock = threading.Lock()
groups = []
groups_lock = threading.Lock()
admins = [7774742430]
owner_id = 7774742430
stop_gali = False
stop_gali_lock = threading.Lock()

CHANNEL_LINK = "https://t.me/+LfpQeLWVdZUwNjE1"
GROUP_LINK = "https://t.me/+zCYcDR2SIYsxOWU1"
OWNER_LINK = "https://t.me/REVENGEKING199"

# List of insults (Note: Consider moderating content to comply with Telegram's terms)
galis = [
    "Teri maa ki chut me solar panel laga dunga",
    "Tere baap ka lund flipkart pe sale pe daal dunga",
    "𝑻𝑬𝑹𝑰 𝑴𝑨𝑨 𝑲𝑶 𝑻𝑶𝑹𝑹𝑬𝑵𝑻 𝑩𝑨𝑵𝑨𝑲𝑬 𝑺𝑬𝑬𝑫 𝑲𝑨𝑹 𝑫𝑼𝑵𝑮𝑨",
    "𝑻𝑬𝑹𝑬 𝑲𝑼𝑻𝑻𝑬 𝑲𝑬 𝑩𝑯𝑶𝑺𝑫𝑬 𝑴𝑬 𝑷𝒀𝑻𝑯𝑶𝑵 𝑹𝑼𝑵 𝑲𝑨𝑹 𝑫𝑼𝑵𝑮𝑨",
    "𝑻𝑬𝑹𝑬 𝑲𝑼𝑻𝑻𝑬 𝑲𝑬 𝑳𝑶𝑫𝑬 𝑲𝑶 𝑨𝑰𝑹𝑫𝑹𝑶𝑷 𝑲𝑨𝑹 𝑫𝑼𝑵𝑮𝑨",
    "𝑻𝑬𝑹𝑬 𝑲𝑼𝑻𝑻𝑬 𝑲𝑶 𝑩𝑨𝑹𝑪𝑶𝑫𝑬 𝑳𝑨𝑮𝑨 𝑲𝑬 𝑺𝑪𝑨𝑵 𝑲𝑨𝑹𝑾𝑨𝑨",
]

def load_approved_users():
    users = []
    if os.path.exists(APPROVED_USERS_FILE):
        with open(APPROVED_USERS_FILE, "r") as f:
            for line in f:
                data = line.strip().split(',')
                if len(data) == 2:
                    try:
                        users.append({'id': int(data[0]), 'username': data[1]})
                    except ValueError:
                        logging.error(f"Invalid user ID in approved_users.txt: {data[0]}")
    return users

def save_approved_users():
    with approved_users_lock:
        with open(APPROVED_USERS_FILE, "w") as f:
            for user in approved_users:
                f.write(f"{user['id']},{user['username']}\n")

def load_all_users():
    users = set()
    if os.path.exists(ALL_USERS_FILE):
        with open(ALL_USERS_FILE, "r") as f:
            for line in f:
                try:
                    users.add(int(line.strip()))
                except ValueError:
                    logging.error(f"Invalid user ID in all_users.txt: {line.strip()}")
    return users

def save_all_users():
    with all_users_lock:
        with open(ALL_USERS_FILE, "w") as f:
            for user_id in all_users:
                f.write(f"{user_id}\n")

def load_groups():
    group_ids = []
    if os.path.exists(GROUPS_FILE):
        with open(GROUPS_FILE, "r") as f:
            for line in f:
                try:
                    group_ids.append(int(line.strip()))
                except ValueError:
                    logging.error(f"Invalid group ID in groups.txt: {line.strip()}")
    return group_ids

def save_groups():
    with groups_lock:
        with open(GROUPS_FILE, "w") as f:
            for group_id in groups:
                f.write(f"{group_id}\n")

approved_users = load_approved_users()
all_users = load_all_users()
groups = load_groups()

# Track group chats when the bot is added or receives messages
@bot.message_handler(content_types=['new_chat_members'])
def handle_new_chat_members(message):
    for member in message.new_chat_members:
        if member.id == bot.get_me().id:  # Bot was added to a group
            chat_id = message.chat.id
            with groups_lock:
                if chat_id not in groups:
                    groups.append(chat_id)
                    save_groups()
                    logging.info(f"Bot added to group: {chat_id}")

@bot.message_handler(func=lambda msg: msg.chat.type in ['group', 'supergroup'])
def track_group_messages(message):
    chat_id = message.chat.id
    with groups_lock:
        if chat_id not in groups:
            groups.append(chat_id)
            save_groups()
            logging.info(f"Tracked new group: {chat_id}")

@bot.message_handler(commands=["start"])
def welcome(message):
    user_id = message.from_user.id
    username = message.from_user.username or "NoUsername"
    name = message.from_user.first_name

    # Track user in all_users
    with all_users_lock:
        if user_id not in all_users:
            all_users.add(user_id)
            save_all_users()

    if any(user['id'] == user_id for user in approved_users) or user_id in admins or user_id == owner_id:
        bot.reply_to(message,
            "✨ 𝙒𝙚𝙡𝙘𝙤𝙢𝙚 𝙩𝙤 𝙏𝙝𝙚 𝙐𝙡𝙩𝙞𝙢𝙖𝙩𝙚 𝙂𝙖𝙡𝙞 𝘽𝙤𝙩 ✨\n\n"
            "👑 Owner Commands:\n"
            "- /admin <user_id>\n"
            "- /remove_admin <user_id>\n"
            "- /list_admins\n"
            "- /broadcast <text>\n\n"
            "🛡️ Admin Commands:\n"
            "- /approve <user_id>\n"
            "- /remove <user_id>\n"
            "- /remove_all\n"
            "- /list_approved\n\n"
            "🔥 User Commands:\n"
            "- /fuck <username>\n"
            "- /stop\n"
            "- /ping"
        )
    else:
        bot.send_message(user_id,
            f"⚠️ To use this bot, follow these steps:\n\n"
            f"1️⃣ Join our Channel 👉 [Join Channel]({CHANNEL_LINK})\n"
            f"2️⃣ Join our Group 👉 [Join Group]({GROUP_LINK})\n"
            f"3️⃣ After joining, send a DM to the owner.\n\n"
            f"👑 Owner: [Click to DM]({OWNER_LINK})\n\n"
            f"⏳ Once approved, you'll be able to use the bot features.",
            parse_mode="Markdown")

        if user_id != owner_id:
            try:
                bot.send_message(owner_id, f"👤 New user started the bot:\n• Name: {name}\n• Username: @{username}\n• ID: `{user_id}`", parse_mode="Markdown")
            except Exception as e:
                logging.error(f"Failed to notify owner: {str(e)}")

@bot.message_handler(commands=["ping"])
def ping(message):
    start_time = time.time()
    sent = bot.reply_to(message, "Pinging...")
    end_time = time.time()
    latency = round((end_time - start_time) * 1000)
    bot.edit_message_text(f"🏓 Pong! {latency}ms", message.chat.id, sent.message_id)

@bot.message_handler(commands=["admin"])
def make_admin(message):
    if message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only the owner can use this command.")
        return
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "Usage: /admin <user_id>")
        return
    try:
        uid = int(parts[1])
        if uid not in admins:
            admins.append(uid)
            bot.reply_to(message, f"✅ User {uid} promoted to admin.")
        else:
            bot.reply_to(message, f"ℹ️ User {uid} is already an admin.")
    except ValueError:
        bot.reply_to(message, "❌ Invalid user ID.")

@bot.message_handler(commands=["remove_admin"])
def remove_admin(message):
    if message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only the owner can remove admins.")
        return
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "Usage: /remove_admin <user_id>")
        return
    try:
        uid = int(parts[1])
        if uid == owner_id:
            bot.reply_to(message, "❌ You can't remove yourself (owner).")
            return
        if uid in admins:
            admins.remove(uid)
            bot.reply_to(message, f"✅ Admin {uid} removed.")
        else:
            bot.reply_to(message, "⚠️ User is not an admin.")
    except ValueError:
        bot.reply_to(message, "❌ Invalid user ID.")

@bot.message_handler(commands=["list_admins"])
def list_admins(message):
    if message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only the owner can view admins.")
        return
    if not admins:
        bot.reply_to(message, "📭 No admins found.")
        return
    reply = "👮 Admins:\n"
    for uid in admins:
        try:
            user = bot.get_chat(uid)
            username = f"@{user.username}" if user.username else "NoUsername"
            reply += f"- {uid} ({username})\n"
        except Exception as e:
            reply += f"- {uid} (Unknown)\n"
            logging.error(f"Failed to get admin info for {uid}: {str(e)}")
    bot.reply_to(message, reply)

@bot.message_handler(commands=["approve"])
def approve_user(message):
    if message.from_user.id not in admins and message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only admins can approve users. DM @REVENGEKING199.")
        return
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "Usage: /approve <user_id>")
        return
    try:
        uid = int(parts[1])
        user_obj = bot.get_chat(uid)
        username = user_obj.username or "NoUsername"
        with approved_users_lock:
            for user in approved_users:
                if user['id'] == uid:
                    bot.reply_to(message, "✅ User already approved.")
                    return
            approved_users.append({'id': uid, 'username': username})
            save_approved_users()
        bot.reply_to(message, f"✅ Approved user {uid} (@{username})")
    except ValueError:
        bot.reply_to(message, "❌ Invalid user ID.")
    except Exception as e:
        bot.reply_to(message, "❌ User not found or error occurred.")
        logging.error(f"Failed to approve user {parts[1]}: {str(e)}")

@bot.message_handler(commands=["remove"])
def remove_user(message):
    if message.from_user.id not in admins and message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only admins can remove users. DM @REVENGEKING199.")
        return
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "Usage: /remove <user_id>")
        return
    try:
        uid = int(parts[1])
        with approved_users_lock:
            for user in approved_users:
                if user['id'] == uid:
                    approved_users.remove(user)
                    save_approved_users()
                    bot.reply_to(message, f"❌ Removed user {uid}")
                    return
        bot.reply_to(message, "⚠️ User not found.")
    except ValueError:
        bot.reply_to(message, "❌ Invalid user ID.")

@bot.message_handler(commands=["remove_all"])
def remove_all_users(message):
    if message.from_user.id not in admins and message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only admins can clear approved users. DM @REVENGEKING199.")
        return
    with approved_users_lock:
        approved_users.clear()
        save_approved_users()
    bot.reply_to(message, "🧹 All approved users removed.")

@bot.message_handler(commands=["list_approved"])
def list_approved(message):
    if message.from_user.id not in admins and message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only admins can view approved users. DM @REVENGEKING199.")
        return
    with approved_users_lock:
        if not approved_users:
            bot.reply_to(message, "📭 No users are currently approved.")
            return
        reply = "✅ Approved Users:\n"
        for user in approved_users:
            uname = f"@{user['username']}" if user['username'] != "NoUsername" else "NoUsername"
            reply += f"- {user['id']} ({uname})\n"
    bot.reply_to(message, reply)

@bot.message_handler(commands=["broadcast"])
def broadcast_message(message):
    if message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 Only the owner can use this command. DM @REVENGEKING199.")
        return
    
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "Usage: /broadcast <text>")
        return
    
    broadcast_text = parts[1]
    if not broadcast_text:
        bot.reply_to(message, "❌ Please provide a message to broadcast.")
        return
    
    bot.reply_to(message, "📢 Starting broadcast to all users and groups...")
    sent_count = 0
    failed_count = 0

    # Broadcast to all users who started the bot
    with all_users_lock:
        for user_id in all_users:
            try:
                bot.send_message(user_id, f"📩 Broadcast Message:\n{broadcast_text}")
                sent_count += 1
                time.sleep(0.1)  # Small delay to avoid rate limits
            except ApiTelegramException as e:
                if "Too Many Requests" in str(e).lower():
                    time.sleep(10)  # Wait longer if rate limit is hit
                elif "chat not found" in str(e).lower() or "blocked by user" in str(e).lower():
                    failed_count += 1
                    logging.warning(f"Cannot send to user {user_id}: User blocked or chat not found")
                else:
                    failed_count += 1
                    logging.error(f"Failed to send broadcast to user {user_id}: {str(e)}")
            except Exception as e:
                failed_count += 1
                logging.error(f"Unexpected error sending to user {user_id}: {str(e)}")

    # Broadcast to all known groups
    with groups_lock:
        for group_id in groups:
            try:
                bot.send_message(group_id, f"📩 Broadcast Message:\n{broadcast_text}")
                sent_count += 1
                time.sleep(0.1)  # Small delay to avoid rate limits
            except ApiTelegramException as e:
                if "Too Many Requests" in str(e).lower():
                    time.sleep(10)  # Wait longer if rate limit is hit
                elif "chat not found" in str(e).lower() or "bot was kicked" in str(e).lower():
                    failed_count += 1
                    logging.warning(f"Cannot send to group {group_id}: Bot kicked or chat not found")
                else:
                    failed_count += 1
                    logging.error(f"Failed to send broadcast to group {group_id}: {str(e)}")
            except Exception as e:
                failed_count += 1
                logging.error(f"Unexpected error sending to group {group_id}: {str(e)}")

    bot.reply_to(message, f"✅ Broadcast completed!\nSent to: {sent_count} chats\nFailed: {failed_count} chats")

@bot.message_handler(commands=["fuck"])
def send_all_galis(message):
    global stop_gali
    if message.from_user.id not in [u['id'] for u in approved_users] and message.from_user.id not in admins and message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 You are not approved to use this command. DM @REVENGEKING199.")
        return
    parts = message.text.split()
    if len(parts) != 2:
        bot.reply_to(message, "Usage: /fuck <username>")
        return
    username = parts[1]
    bot.reply_to(message, f"🔥 Starting gali spam for {username}...")

    def spam():
        with stop_gali_lock:
            local_stop_gali = stop_gali
        while not local_stop_gali:
            random.shuffle(galis)
            for gali in galis:
                with stop_gali_lock:
                    if stop_gali:
                        return
                try:
                    bot.send_message(message.chat.id, f"{username} {gali}")
                    time.sleep(1)  # Increased delay to avoid rate limits
                except ApiTelegramException as e:
                    if "Too Many Requests" in str(e).lower():
                        time.sleep(10)
                    else:
                        logging.error(f"Error sending gali to {message.chat.id}: {str(e)}")
                        continue
                except Exception as e:
                    logging.error(f"Unexpected error in gali spam: {str(e)}")
                    continue
                with stop_gali_lock:
                    local_stop_gali = stop_gali

    with stop_gali_lock:
        stop_gali = False
    t = threading.Thread(target=spam)
    t.daemon = True
    t.start()

@bot.message_handler(commands=["stop"])
def stop_galis(message):
    global stop_gali
    if message.from_user.id not in [u['id'] for u in approved_users] and message.from_user.id not in admins and message.from_user.id != owner_id:
        bot.reply_to(message, "🚫 You are not approved to use this command. DM @REVENGEKING199.")
        return
    with stop_gali_lock:
        stop_gali = True
    bot.reply_to(message, "🛑 Stopping all galis...")

@bot.message_handler(func=lambda msg: msg.chat.type == 'private')
def notify_owner_on_message(msg):
    if msg.from_user.id != owner_id:
        try:
            bot.send_message(owner_id, f"📩 Message from {msg.from_user.first_name} (@{msg.from_user.username or 'NoUsername'}):\n{msg.text}")
        except Exception as e:
            logging.error(f"Failed to notify owner: {str(e)}")

print("Bot is running...")
bot.infinity_polling()