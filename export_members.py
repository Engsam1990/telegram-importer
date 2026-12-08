import os
import time
import random
from telethon.sync import TelegramClient
from telethon.errors import FloodWaitError, UserAlreadyParticipantError
from telethon.tl.functions.channels import InviteToChannelRequest

# Replace with your API credentials
api_id = int(os.environ["TELEGRAM_API_ID"])
api_hash = os.environ["TELEGRAM_API_HASH"]
#1002646652075 1001272093337  1002120744904
source_group      = -1001272093337
destination_group = -1002507060639

client = TelegramClient('session_name', api_id, api_hash)

async def migrate_members():
    await client.start()

    try:
        # Get participants in both groups
        source_members = await client.get_participants(source_group)
        destination_members = await client.get_participants(destination_group)

        # Create a set of user IDs already in the destination group
        destination_user_ids = {user.id for user in destination_members}

        for user in source_members:
            try:
                username = user.username if user.username else f"ID_{user.id}"

                # Skip if user is already in the destination group
                if user.id in destination_user_ids:
                    print(f"⚠️ Skipping {username} - Already in destination group")
                    continue

                # Invite user
                await client(InviteToChannelRequest(destination_group, [user]))
                print(f"✅ Added {username} to {destination_group}")

                # Random delay to prevent rate limits
                delay = random.randint(400, 800)
                print(f"⏳ Waiting {delay} seconds before next invite...")
                time.sleep(delay)

            except UserAlreadyParticipantError:
                print(f"⚠️ {username} is already in the group. Skipping.")

            except FloodWaitError as e:
                print(f"🚨 Too many requests! Waiting {e.seconds} seconds before retrying...")
                time.sleep(e.seconds)

            except Exception as e:
                print(f"❌ Failed to add {username}: {e}")

    except Exception as e:
        print(f"🚨 Error: {e}")

with client:
    client.loop.run_until_complete(migrate_members())
