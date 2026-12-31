import html
import re
import threading
import time
import telebot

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


def format_player_card(data: dict) -> str:
    b = data["BasicInformation"]
    a = data["ActivityInformation"]
    g = data["GuildInformation"]
    p = data["PetDetails"]
    l = data["LeaderInformation"]

    ban_badge = "🔴 BANNED" if data["BanStatus"] == "BANNED" else ("🟢 UNBANNED" if data["BanStatus"] == "UNBANNED" else "⚪ UNKNOWN")

    lines = [
        f"⚡ <b>{config.BRAND_NAME} PLAYER INFO</b> ⚡",
        "━━━━━━━━━━━━━━━━━━━━",
        f"🌐 <b>Server:</b> {_esc(data['server_used'])}  |  <b>Status:</b> {ban_badge}",
        "",
        "👤 <b>BASIC INFORMATION</b>",
        f"• Name: <code>{_esc(b['Name'])}</code>",
        f"• UID: <code>{_esc(b['UID'])}</code>",
        f"• Level: <b>{_esc(b['Level'])}</b>  |  EXP: <b>{_esc(b['Exp'])}</b>",
        f"• Region: <b>{_esc(b['Region'])}</b>  |  Likes: <b>{_esc(b['Likes'])}</b>",
        f"• Prime Level: <b>{_esc(b['PrimeLevel'])}</b>  |  Honor Score: <b>{_esc(b['HonorScore'])}</b>",
        f"• Title: {_esc(b['Title'])}",
        f"• Bio: <i>{_esc(b['Signature'])}</i>",
        "",
        "🎮 <b>ACTIVITY INFORMATION</b>",
        f"• Recent OB: <b>{_esc(a['MostRecentOB'])}</b>  |  Booyah Pass: <b>{_esc(a['BooyahPass'])}</b>",
        f"• BP Badges: <b>{_esc(a['CurrentBpBadges'])}</b>",
        f"• BR Rank: <b>{_esc(a['BRRank'])}</b> ({_esc(a['BRPoints'])} pts)",
        f"• Created At: {_esc(a['CreatedAt'])}",
        f"• Last Login: {_esc(a['LastLogin'])}",
        "",
        "🏰 <b>GUILD INFORMATION</b>",
        f"• Guild Name: {_esc(g['GuildName'])}",
        f"• Guild ID: <code>{_esc(g['GuildID'])}</code>  |  Level: <b>{_esc(g['GuildLevel'])}</b>",
        f"• Members: <b>{_esc(g['LiveMembers'])}/{_esc(g['MaxMembers'])}</b>",
        "",
        "🐾 <b>PET DETAILS</b>",
        f"• Equipped: <b>{_esc(p['Equipped'])}</b>  |  Name: {_esc(p['PetNick'])}",
        f"• Type: {_esc(p['PetType'])}  |  Level: <b>{_esc(p['PetLevel'])}</b>",
        f"• Skill: {_esc(p['PetSkill'])}  |  Skin: {_esc(p['PetSkin'])}",
    ]

    if str(l.get("UID", "N/A")) != "N/A":
        lines.extend([
            "",
            "👑 <b>GUILD LEADER</b>",
            f"• Name: <code>{_esc(l['Name'])}</code>  |  UID: <code>{_esc(l['UID'])}</code>",
            f"• Level: <b>{_esc(l['Level'])}</b>  |  BR Rank: <b>{_esc(l['BRRank'])}</b> ({_esc(l['BRPoints'])} pts)",
            f"• Last Login: {_esc(l['LastLogin'])}",
        ])

    lines.extend([
        "━━━━━━━━━━━━━━━━━━━━",
        f"⏳ <i>This message will auto-delete in {config.AUTO_DELETE_SECONDS // 60} minutes.</i>",
        f"👑 <b>Powered by {config.BRAND_NAME}</b>",
    ])
    return "\n".join(lines)


def _send_and_autodelete(message, text: str):
    sent = bot.reply_to(message, text, disable_web_page_preview=True)
    _schedule_delete(message.chat.id, [message.message_id, sent.message_id])
    return sent


def _handle_uid_lookup(message, uid: str):
    if not re.fullmatch(r"\d{5,15}", uid):
        _send_and_autodelete(
            message,
            f"⚠️ <b>Invalid UID</b>
"
            f"Please send a valid numeric Free Fire UID (5–15 digits).

"
            f"Example: <code>19631501399</code>

"
            f"👑 <b>Powered by {config.BRAND_NAME}</b>",
        )
        return

    wait_msg = bot.reply_to(
        message,
        f"🔎 Fetching player info for <code>{_esc(uid)}</code>...
Please wait a moment.",
    )

    try:
        data = ff_engine.fetch_player_info(uid)
    except Exception:
        data = None

    if not data:
        try:
            bot.edit_message_text(
                f"❌ <b>Player Not Found</b>
"
                f"Could not fetch information for UID <code>{_esc(uid)}</code>.
"
                f"Please double-check the UID or try again in a few seconds.

"
                f"👑 <b>Powered by {config.BRAND_NAME}</b>",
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
        )
    except Exception:
        sent = bot.send_message(message.chat.id, card, disable_web_page_preview=True)
        _schedule_delete(message.chat.id, [message.message_id, wait_msg.message_id, sent.message_id])
        return

    _schedule_delete(message.chat.id, [message.message_id, wait_msg.message_id])


@bot.message_handler(commands=["start", "help"])
def cmd_start(message):
    _send_and_autodelete(
        message,
        f"⚡ <b>Welcome to {config.BRAND_NAME} FF Info Bot</b> ⚡
"
        "━━━━━━━━━━━━━━━━━━━━
"
        "Send any Free Fire UID to get complete player details instantly.

"
        "<b>Usage:</b>
"
        "• Send UID directly: <code>19631501399</code>
"
        "• Or use command: <code>/info 19631501399</code>

"
        f"⏳ All messages auto-delete after {config.AUTO_DELETE_SECONDS // 60} minutes.
"
        "━━━━━━━━━━━━━━━━━━━━
"
        f"👑 <b>Powered by {config.BRAND_NAME}</b>",
    )


@bot.message_handler(commands=["info"])
def cmd_info(message):
    parts = message.text.strip().split()
    if len(parts) < 2:
        _send_and_autodelete(
            message,
            f"⚠️ <b>Missing UID</b>
"
            f"Usage: <code>/info 19631501399</code>

"
            f"👑 <b>Powered by {config.BRAND_NAME}</b>",
        )
        return
    _handle_uid_lookup(message, parts[1].strip())


@bot.message_handler(func=lambda msg: True)
def handle_any_message(message):
    text = (message.text or "").strip()

    # Unknown slash command
    if text.startswith("/"):
        _send_and_autodelete(
            message,
            f"❌ <b>Invalid Command</b>
"
            f"This bot is read-only and only supports player info lookups.

"
            f"<b>Valid Usage:</b>
"
            f"• Send UID directly: <code>19631501399</code>
"
            f"• <code>/info &lt;UID&gt;</code>
"
            f"• <code>/help</code>

"
            f"👑 <b>Powered by {config.BRAND_NAME}</b>",
        )
        return

    # Plain numeric UID
    if re.fullmatch(r"\d+", text):
        _handle_uid_lookup(message, text)
        return

    # Any other invalid input
    _send_and_autodelete(
        message,
        f"⚠️ <b>Invalid Input</b>
"
        f"Please send a valid Free Fire numeric UID only.

"
        f"Example: <code>19631501399</code>

"
        f"👑 <b>Powered by {config.BRAND_NAME}</b>",
    )


def run_bot():
    if not config.TELEGRAM_BOT_TOKEN or config.TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("⚠️ TELEGRAM_BOT_TOKEN is not set. Telegram bot polling skipped.")
        return
    print(f"🤖 {config.BRAND_NAME} Telegram Bot started...")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)
