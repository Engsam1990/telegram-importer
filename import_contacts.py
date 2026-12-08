import os
import csv
import time
import asyncio
from datetime import datetime
from telethon.sync import TelegramClient
from telethon.tl.functions.contacts import ImportContactsRequest, GetContactsRequest
from telethon.tl.types import InputPhoneContact

# Your Telegram API credentials
api_id = int(os.environ["TELEGRAM_API_ID"])
api_hash = os.environ["TELEGRAM_API_HASH"]

# Use a session name to persist login
client = TelegramClient('session_name', api_id, api_hash)

# Enable this if you want to refresh previously imported contacts
REIMPORT_DUPLICATES = True

# Sync contacts using multiple mechanisms
async def sync_contacts():
    try:
        print("🔄 [1] GetContactsRequest sync...")
        contacts = await client(GetContactsRequest(hash=0))
        print(f"🔄 Synced via GetContactsRequest: {len(contacts.users)} users.")

        print("🌀 [2] Soft ImportContactsRequest sync with empty list...")
        result = await client(ImportContactsRequest([]))
        print("🌀 Soft sync result:", result.stringify())

    except Exception as e:
        print(f"⚠️ Sync failed: {e}")

async def check_and_import_contacts():
    await client.start()

    validated_contacts = []
    last_full_sync = datetime.now()

    # Read contacts from CSV
    with open('contacts.csv', newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for index, row in enumerate(reader):
            if len(row) < 2:
                continue

            name, phone = row[0].strip(), row[-1].strip()
            phone = phone.replace(' ', '').replace('-', '')
            if not phone.startswith('+'):
                phone = '+254' + phone[-9:]  # Kenyan fallback

            # 🔁 Sync before every check
            await sync_contacts()

            try:
                # Check if number is on Telegram
                user = await client.get_entity(phone)
                print(f"✅ {phone} is registered as {user.first_name} {getattr(user, 'last_name', '')}")

                # Store contact for later import
                contact = InputPhoneContact(client_id=0, phone=phone, first_name=name, last_name='')
                validated_contacts.append(contact)

                # Optional: immediate import (for sync + refresh)
                if REIMPORT_DUPLICATES:
                    result = await client(ImportContactsRequest([contact]))
                    print(f"📲 Soft re-import for {phone}: {len(result.users)} added.")
                    await asyncio.sleep(1)

            except Exception as e:
                print(f"⚠️ {phone} is not registered or lookup failed: {e}")

            # ⏱ Periodic full sync every 10 seconds
            if (datetime.now() - last_full_sync).total_seconds() > 10:
                await sync_contacts()
                last_full_sync = datetime.now()

            # 💨 Short delay to avoid flood
            await asyncio.sleep(1.5)

    # Final batch import of all found contacts
    if validated_contacts and not REIMPORT_DUPLICATES:
        try:
            result = await client(ImportContactsRequest(validated_contacts))
            print("📥 Final bulk import result:")
            print(result.stringify())
        except Exception as import_error:
            print(f"⚠️ Error during final import: {import_error}")
    else:
        print("🚫 No new contacts to import.")

with client:
    client.loop.run_until_complete(check_and_import_contacts())
