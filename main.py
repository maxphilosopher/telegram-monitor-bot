# Telegram monitoring bot with:
# 1. Real-time updates every minute
# 2. Keyword filtering
# 3. Forwarding filtered messages to bot chat
# 4. Summary analysis at 16:30

import asyncio
from datetime import datetime, time
from telethon import TelegramClient, events
from telethon.tl.types import PeerChannel
from telethon.tl.functions.messages import GetHistoryRequest
from collections import deque
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# === CONFIGURATION ===
api_id = 24500642
api_hash = '702f81e05edd280cda79b0a2429fb176'
phone_number = '+380673700839'
target_channel = 'interlogistik'
forward_chat_id = '@interlogistik'  # Chat ID or @channelname
keywords = ['цистер', 'налив', 'сік', 'яблук', 'концентрат']

client = TelegramClient('session_name', api_id, api_hash)
filtered_messages = deque(maxlen=1000)  # stores filtered messages for analysis

async def fetch_and_filter():
    entity = await client.get_entity(target_channel)
    history = await client(GetHistoryRequest(
        peer=entity,
        limit=50,
        offset_date=None,
        offset_id=0,
        max_id=0,
        min_id=0,
        add_offset=0,
        hash=0
    ))
    for msg in history.messages:
        if msg.message and any(k in msg.message.lower() for k in keywords):
            line = f"[{msg.date.strftime('%Y-%m-%d %H:%M')}] {msg.message}"
            filtered_messages.append(line)
            await client.send_message(forward_chat_id, line)

async def daily_summary():
    if not filtered_messages:
        await client.send_message(forward_chat_id, "[Summary] No relevant messages found today.")
        return

    summary_text = "\n\n".join(list(filtered_messages)[-50:])  # last 50 filtered
    await client.send_message(forward_chat_id, f"[Daily Summary at 16:30]\n{summary_text}")
    filtered_messages.clear()

async def main():
    await client.start(phone=phone_number)
    scheduler = AsyncIOScheduler()
    scheduler.add_job(fetch_and_filter, 'interval', minutes=1)
    scheduler.add_job(daily_summary, 'cron', hour=16, minute=30)
    scheduler.start()
    print("Bot is running...")
    await asyncio.Event().wait()  # keep the script alive

if __name__ == '__main__':
    asyncio.run(main())