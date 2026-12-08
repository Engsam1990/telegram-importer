import os
import pandas as pd
import re
import time
from datetime import datetime, timedelta
from telethon.sync import TelegramClient
from telethon.errors import PeerFloodError, FloodWaitError, UserPrivacyRestrictedError
from telethon.tl.functions.messages import ExportChatInviteRequest

# Telegram API credentials
api_id = int(os.environ["TELEGRAM_API_ID"])
api_hash = os.environ["TELEGRAM_API_HASH"]
destination_group = -4640517407  # Your group ID

# Delay between invites in seconds
MIN_DELAY = 10

# Load contacts (last column assumed to contain phone numbers)
contacts = pd.read_csv("contacts.csv")
phone_numbers = contacts.iloc[:, -1]

last_invite_time = datetime.now() - timedelta(seconds=MIN_DELAY)

with TelegramClient('session_name', api_id, api_hash) as client:
    # Generate an invite link for the group
    try:
        invite = client(ExportChatInviteRequest(destination_group))
        invite_link = invite.link
        print("📎 Invite link generated:", invite_link)
    except Exception as e:
        print("❌ Failed to generate invite link:", e)
        exit()

    # Fetch current group members
    group_entity = client.get_entity(destination_group)
    participants = client.get_participants(group_entity)
    existing_ids = {p.id for p in participants}

    for phone in phone_numbers:
        phone_str = str(phone).strip()
        if not phone_str.startswith("+"):
            phone_str = "+" + phone_str

        try:
            now = datetime.now()
            wait_time = MIN_DELAY - (now - last_invite_time).total_seconds()
            if wait_time > 0:
                print(f"⏳ Waiting {round(wait_time, 1)} seconds before next invite...")
                time.sleep(wait_time)

            user = client.get_entity(phone_str)

            if user.id in existing_ids:
                print(f"✅ {phone_str} is already in the group.")
                continue

            message = f"Hello! You're invited to join our Telegram group: {invite_link}"
            client.send_message(user, message)
            print(f"📩 Sent invite to {phone_str}")
            last_invite_time = datetime.now()

        except FloodWaitError as e:
            # If a FloodWaitError is raised, we will use the wait time from the error
            print(f"🚨 Too many requests! (caused by SendMessageRequest) Waiting {e.seconds} seconds before retrying...")
            time.sleep(e.seconds)

        except PeerFloodError as e:
            # If PeerFloodError occurs, we will handle it using the FloodWaitError's wait time
            if 'seconds' in dir(e):
                # If the PeerFloodError contains the wait time like FloodWaitError
                wait_seconds = e.seconds
            else:
                # If no specific wait time from PeerFloodError, default to 12 hours
                wait_seconds = 12 * 60 * 60

            ban_time = datetime.now()
            retry_time = ban_time + timedelta(seconds=wait_seconds)
            print("🚫 Peer flood detected. You are temporarily banned from sending messages.")
            print(f"🕒 Ban occurred at: {ban_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"🔁 Suggested retry after: {retry_time.strftime('%Y-%m-%d %H:%M:%S')} ({wait_seconds} seconds later)")
            break  # Stop further processing to avoid further bans

        except UserPrivacyRestrictedError:
            print(f"🔒 Cannot message {phone_str} due to their privacy settings.")

        except Exception as e:
            print(f"⚠️ Failed to invite {phone_str}: {e}")
            time.sleep(5)
