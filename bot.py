import html
import re
import threading
import time
import telebot
from telebot import types

import config
import ff_engine

bot = telebot.TeleBot(config.TELEGRAM_BOT_TOKEN, parse_mode="HTML")


def _schedule_delete(chat_id: int, message_ids: list, delay: int = None):
    if delay is None:
        delay = config.AUTO_DELETE_SECONDS

    def _delete_worker():
        time.sleep(delay)
        for msg_id in message_ids:
            try:
                bot.delete_message(chat_id, msg_id)
            except Exception:
                pass

    t = threading.Thread(target=_delete_worker, daemon=True)
    t.start()


def _esc(val) -> str:
    return html.escape(str(val))


def _make_buttons():
    kb = types.InlineKeyboardMarkup(row_width=1)
    # Apna Telegram username ya channel link yahan daal sakte hain
    btn = types.InlineKeyboardButton(text="👑 POWERED BY SPYRO", url="https://t.me/telegram")
    kb.add(btn)
    return kb


def format_player_card(data: dict) -> str:
    b = data["BasicInformation"]
    a = data["ActivityInformation"]
    g = data["GuildInformation"]
    p = data["PetDetails"]
    l = data["LeaderInformation"]

    ban_badge = (
        "🔴 BANNED"
        if data["BanStatus"] == "BANNED"
        else ("🟢 UNBANNED" if data["BanStatus"] == "UNBANNED" else "⚪ UNKNOWN")
    )

    lines = [
        "━━━━━━━━━━━━━━━━━━━━",
        f"⚡ <b>{config.BRAND_NAME} PLAYER PROFILE</b> ⚡",
        "━━━━━━━━━━━━━━━━━━━━",
        "",
        "👤 <b>BASIC INFORMATION</b>",
        "┌───────────────────",
        f"├─ 🏷️ <b>Name:</b> <code>{_esc(b['Name'])}</code>",
        f"├─ 🆔 <b>UID:</b> <code>{_esc(b['UID'])}</code>",
        f"├─ 🌐 <b>Server:</b> <b>{_esc(data['server_used'])}</b>  |  {ban_badge}",
        f"├─ ⭐ <b>Level:</b> <b>{_esc(b['Level'])}</b>  (EXP: {_esc(b['Exp'])})",
        f"├─ ❤️ <b>Likes:</b> <b>{_esc(b['Likes'])}</b>  |  <b>Honor:</b> {_esc(b['HonorScore'])}",
        f"├─ 💎 <b>Prime:</b> <b>{_esc(b['PrimeLevel'])}</b>  |  <b>Title:</b> {_esc(b['Title'])}",
        f"└─ 📝 <b>Bio:</b> <i>{_esc(b['Signature'])}</i>",
        "",
        "🎮 <b>ACTIVITY & RANK</b>",
        "┌───────────────────",
        f"├─ 🔄 <b>Recent OB:</b> <b>{_esc(a['MostRecentOB'])}</b>",
        f"├─ 🎟️ <b>Booyah Pass:</b> <b>{_esc(a['BooyahPass'])}</b> (Badges: {_esc(a['CurrentBpBadges'])})",
        f"├─ 🏆 <b>BR Rank:</b> <b>{_esc(a['BRRank'])}</b> ({_esc(a['BRPoints'])} pts)",
        f"├─ 📅 <b>Created:</b> {_esc(a['CreatedAt'])}",
        f"└─ 🕒 <b>Last Login:</b> {_esc(a['LastLogin'])}",
        "",
        "🏰 <b>GUILD INFORMATION</b>",
        "┌───────────────────",
        f"├─ 🛡️ <b>Name:</b> {_esc(g['GuildName'])}",
        f"├─ 🆔 <b>Guild ID:</b> <code>{_esc(g['GuildID'])}</code>",
        f"├─ 📶 <b>Level:</b> <b>{_esc(g['GuildLevel'])}</b>",
        f"└─ 👥 <b>Members:</b> <b>{_esc(g['LiveMembers'])}/{_esc(g['MaxMembers'])}</b>",
        "",
        "🐾 <b>PET DETAILS</b>",
        "┌───────────────────",
        f"├─ ✅ <b>Equipped:</b> <b>{_esc(p['Equipped'])}</b>",
        f"├─ 🐶 <b>Name:</b> {_esc(p['PetNick'])} ({_esc(p['PetType'])})",
        f"├─ 📈 <b>Level:</b> <b>{_esc(p['PetLevel'])}</b>",
        f"└─ ✨ <b>Skill:</b> {_esc(p['PetSkill'])}",
    ]

    if str(l.get("UID", "N/A")) != "N/A":
        lines.extend([
            "",
            "👑 <b>GUILD LEADER</b>",
            "┌───────────────────",
            f"├─ 🏷️ <b>Name:</b> <code>{_esc(l['Name'])}</code>",
            f"├─ 🆔 <b>UID:</b> <code>{_esc(l['UID'])}</code>",
            f"├─ ⭐ <b>Level:</b> <b>{_esc(l['Level'])}</b>  |  <b>BR:</b> {_esc(l['BRRank'])} ({_esc(l['BRPoints'])} pts)",
            f"└─ 🕒 <b>Last Login:</b> {_esc(l['LastLogin'])}",
        ])

    lines.extend([
        "",
        "━━━━━━━━━━━━━━━━━━━━",
        f"┌─ ⏳ <i>Auto-delete in {config.AUTO_DELETE_SECONDS // 60} min</i>",
        f"└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>",
    ])
    return "\n".join(lines)


def _send_and_autodelete(message, text: str, reply_markup=None):
    sent = bot.reply_to(
        message,
        text,
        disable_web_page_preview=True,
        reply_markup=reply_markup,
    )
    _schedule_delete(message.chat.id, [message.message_id, sent.message_id])
    return sent


def _handle_uid_lookup(message, uid: str):
    if not re.fullmatch(r"\d{5,15}", uid):
        msg = f"""━━━━━━━━━━━━━━━━━━━━
⚠️ <b>INVALID UID</b>
┌───────────────────
├─ Please enter a valid numeric UID
├─ Length: 5–15 digits
└─ Example: <code>19631501399</code>
━━━━━━━━━━━━━━━━━━━━
└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>"""
        _send_and_autodelete(message, msg)
        return

    wait_text = f"""━━━━━━━━━━━━━━━━━━━━
🔎 <b>SEARCHING PLAYER...</b>
┌───────────────────
├─ 🆔 <b>UID:</b> <code>{_esc(uid)}</code>
└─ ⏳ Please wait a moment...
━━━━━━━━━━━━━━━━━━━━"""
    wait_msg = bot.reply_to(message, wait_text)

    try:
        data = ff_engine.fetch_player_info(uid)
    except Exception:
        data = None

    if not data:
        not_found = f"""━━━━━━━━━━━━━━━━━━━━
❌ <b>PLAYER NOT FOUND</b>
┌───────────────────
├─ 🆔 <b>UID:</b> <code>{_esc(uid)}</code>
└─ Double-check UID or try again.
━━━━━━━━━━━━━━━━━━━━
└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>"""
        try:
            bot.edit_message_text(
                not_found,
                chat_id=message.chat.id,
                message_id=wait_msg.message_id,
            )
        except Exception:
            pass
        _schedule_delete(message.chat.id, [message.message_id, wait_msg.message_id])
        return

    card = format_player_card(data)
    try:
        bot.edit_message_text(
            card,
            chat_id=message.chat.id,
            message_id=wait_msg.message_id,
            disable_web_page_preview=True,
            reply_markup=_make_buttons(),
        )
    except Exception:
        sent = bot.send_message(
            message.chat.id,
            card,
            disable_web_page_preview=True,
            reply_markup=_make_buttons(),
        )
        _schedule_delete(message.chat.id, [message.message_id, wait_msg.message_id, sent.message_id])
        return

    _schedule_delete(message.chat.id, [message.message_id, wait_msg.message_id])


@bot.message_handler(commands=["start", "help"])
def cmd_start(message):
    msg = f"""━━━━━━━━━━━━━━━━━━━━
⚡ <b>WELCOME TO {config.BRAND_NAME} INFO BOT</b> ⚡
━━━━━━━━━━━━━━━━━━━━

┌───────────────────
├─ 📩 Send UID directly: <code>19631501399</code>
├─ 💻 Or use command: <code>/info 19631501399</code>
├─ 🔒 Mode: Read-Only (GET Info Only)
└─ ⏳ Auto-delete: {config.AUTO_DELETE_SECONDS // 60} Minutes
━━━━━━━━━━━━━━━━━━━━
└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>"""
    _send_and_autodelete(message, msg, reply_markup=_make_buttons())


@bot.message_handler(commands=["info"])
def cmd_info(message):
    parts = message.text.strip().split()
    if len(parts) < 2:
        msg = f"""━━━━━━━━━━━━━━━━━━━━
⚠️ <b>MISSING UID</b>
┌───────────────────
└─ Usage: <code>/info 19631501399</code>
━━━━━━━━━━━━━━━━━━━━
└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>"""
        _send_and_autodelete(message, msg)
        return
    _handle_uid_lookup(message, parts[1].strip())


@bot.message_handler(func=lambda msg: True)
def handle_any_message(message):
    text = (message.text or "").strip()

    if text.startswith("/"):
        msg = f"""━━━━━━━━━━━━━━━━━━━━
❌ <b>INVALID COMMAND</b>
┌───────────────────
├─ Read-only bot: only UID lookups allowed.
├─ 📩 Send UID: <code>19631501399</code>
├─ 💻 Command: <code>/info &lt;UID&gt;</code>
└─ ℹ️ Help: <code>/help</code>
━━━━━━━━━━━━━━━━━━━━
└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>"""
        _send_and_autodelete(message, msg)
        return

    if re.fullmatch(r"\d+", text):
        _handle_uid_lookup(message, text)
        return

    msg = f"""━━━━━━━━━━━━━━━━━━━━
⚠️ <b>INVALID INPUT</b>
┌───────────────────
├─ Please send a numeric Free Fire UID only.
└─ Example: <code>19631501399</code>
━━━━━━━━━━━━━━━━━━━━
└─ ⚡ <b>POWERED BY {config.BRAND_NAME}</b>"""
    _send_and_autodelete(message, msg)


def run_bot():
    if not config.TELEGRAM_BOT_TOKEN or config.TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("⚠️ TELEGRAM_BOT_TOKEN is not set. Telegram bot polling skipped.")
        return
    print(f"🤖 {config.BRAND_NAME} Telegram Bot started...")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
