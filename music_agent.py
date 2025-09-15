import os
import requests
from dotenv import load_dotenv
from textblob import TextBlob

# Load keys
load_dotenv()
CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

# Step 1: Get Spotify Access Token
def get_access_token():
    url = "https://accounts.spotify.com/api/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {"grant_type": "client_credentials"}
    resp = requests.post(url, headers=headers, data=data,
                         auth=(CLIENT_ID, CLIENT_SECRET))
    return resp.json().get("access_token")

# Step 2: Detect Mood
def detect_mood(text):
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity  # -1 (negative) → +1 (positive)

    if polarity > 0.5:
        return "happy"
    elif polarity > 0:
        return "chill"
    elif polarity < -0.5:
        return "sad"
    else:
        return "focus"

# Step 3: Recommend Music
def recommend_music(mood):
    token = get_access_token()
    headers = {"Authorization": f"Bearer {token}"}

    url = f"https://api.spotify.com/v1/search?q={mood}&type=playlist&limit=5"
    resp = requests.get(url, headers=headers)

    if resp.ok:
        playlists = resp.json()["playlists"]["items"]
        print(f"\n🎶 Playlists for mood: {mood}\n")
        for p in playlists:
            if not p:   # ✅ skip if None
                continue
            name = p.get("name", "Unknown Playlist")
            link = p.get("external_urls", {}).get("spotify")
            if link:
                print("•", name, "👉", link)
            else:
                print("•", name, "(no link available)")
    else:
        print("❌ Error:", resp.text)



# ---- MAIN ----
if __name__ == "__main__":
    user_input = input("How are you feeling today? ")
    mood = detect_mood(user_input)
    print(f"🤖 Detected mood: {mood}")
    recommend_music(mood)
