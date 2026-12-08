import os
from telethon.sync import TelegramClient

api_id = int(os.environ["TELEGRAM_API_ID"])
api_hash = os.environ["TELEGRAM_API_HASH"]

client = TelegramClient('session_name', api_id, api_hash)

async def get_groups():
    await client.start()
    dialogs = await client.get_dialogs()
    
    for chat in dialogs:
        if chat.is_group or chat.is_channel:
            print(f"Name: {chat.title}, ID: {chat.id}")

with client:
    client.loop.run_until_complete(get_groups())
