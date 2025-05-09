#!/usr/bin/env python3
import subprocess
import re

def get_saved_wifi_profiles():
    profiles_data = subprocess.check_output(['netsh', 'wlan', 'show', 'profiles'], encoding='utf-8', errors='ignore')
    profiles = re.findall(r"All User Profile\s*:\s*(.*)", profiles_data)
    return [profile.strip() for profile in profiles]

def get_wifi_password(profile):
    try:
        profile_info = subprocess.check_output(['netsh', 'wlan', 'show', 'profile', profile, 'key=clear'], encoding='utf-8', errors='ignore')
        password = re.search(r"Key Content\s*:\s*(.*)", profile_info)
        if password:
            return password.group(1)
        else:
            return "(No Password)"
    except subprocess.CalledProcessError:
        return "(Access Denied or Error)"

def main():
    profiles = get_saved_wifi_profiles()
    if not profiles:
        print("No Wi-Fi profiles found.")
        return
    
    print(f"📡 Saved Wi-Fi Networks ({len(profiles)} found):\n")
    for i, profile in enumerate(profiles, start=1):
        password = get_wifi_password(profile)
        print(f"{i}. {profile} ➔ Password: {password}")

if __name__ == '__main__':
    main()
