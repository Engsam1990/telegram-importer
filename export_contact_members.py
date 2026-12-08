import os
import csv
import time
import random
from telethon.sync import TelegramClient
from telethon.errors import FloodWaitError, UserAlreadyParticipantError
from telethon.tl.functions.channels import InviteToChannelRequest

# ── YOUR CONFIG ─────────────────────────────────────────────────────
api_id            = int(os.environ["TELEGRAM_API_ID"])
api_hash          = os.environ["TELEGRAM_API_HASH"]
session_name      = 'sessions'               # your .session folder/name
csv_path          = 'numeric_contacts.csv'           # CSV file
destination_group = -1002646652075           # target group/channel ID
delay_range       = (400, 800)               # seconds between invites
# ────────────────────────────────────────────────────────────────────

client = TelegramClient(session_name, api_id, api_hash)

def load_contacts(path):
    """Read CSV, take the last column of each row, normalize to '+<digits>'."""
    out = []
    with open(path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        print("🔍 CSV headers:", reader.fieldnames)
        for i, row in enumerate(reader, start=1):
            raw = list(row.values())[-1]
            print(f"Row {i} raw value:", raw)
            if not raw:
                continue
            digits = ''.join(filter(str.isdigit, str(raw)))
            if len(digits) >= 8:
                phone = '+' + digits
                out.append(phone)
                print(f"  → normalized to {phone}")
    # dedupe, preserve order
    return list(dict.fromkeys(out))

async def migrate_members():
    await client.start()
    print("✅ Logged in")

    contacts = load_contacts(csv_path)
    print(f"📥 Loaded {len(contacts)} contacts from CSV")

    # fetch existing members to skip
    dest = await client.get_participants(destination_group)
    dest_ids = {u.id for u in dest}

    for idx, phone in enumerate(contacts, start=1):
        try:
            user = await client.get_entity(phone)   # resolve to User
            if user.id in dest_ids:
                print(f"⚠️ [{idx}] {phone} already in destination, skipping")
            else:
                await client(InviteToChannelRequest(destination_group, [user]))
                print(f"✅ [{idx}] Invited {phone}")

        except UserAlreadyParticipantError:
            print(f"⚠️ [{idx}] {phone} already participant")

        except FloodWaitError as e:
            print(f"🚨 FloodWait {e.seconds}s at [{idx}] {phone}")
            time.sleep(e.seconds)

        except Exception as e:
            print(f"❌ [{idx}] Failed to invite {phone}: {e}")

        # delay before next
        wait = random.randint(*delay_range)
        print(f"⏳ Waiting {wait}s before next…")
        time.sleep(wait)

    print("🎉 All done")
    await client.disconnect()

if __name__ == '__main__':
    client.loop.run_until_complete(migrate_members())
