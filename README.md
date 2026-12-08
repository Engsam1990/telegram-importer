# telegram-importer

Small Telethon/Selenium toolkit for exporting Telegram group members and sending invites. Eight scripts, no bundled runtime - bring your own Python 3.13.

## Setup

python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

Set your Telegram API credentials as environment variables (never commit them):

set TELEGRAM_API_ID=...
set TELEGRAM_API_HASH=...

Supply your own contacts.csv - data files are gitignored and never committed.

## Scripts

checkgroupids.py, export_contact_members.py, export_members.py,
export_members_mary.py, extractcontactwhatsapp.py, import_contacts.py,
sendinvite.py, wifi_passwords.py

## Security note

.session files, browser profiles and harvested CSVs are never committed to this repo. If one ever slips in, terminate the Telegram session immediately (Settings -> Devices -> Terminate all other sessions) and purge it from history - deleting the file from the tree is not enough.
