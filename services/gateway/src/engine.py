import os
import time
from google import genai
import yt_dlp

# Use your API Key
API_KEY = "AIzaSyAWXfCk0Q8ZXpCEZ4FLe21d95iXJYwJwao"
client = genai.Client(api_key=API_KEY)

def start_v_sense_chat(url):
    video_filename = "v_sense_temp.mp4"
    
    # 1. Download Video (720p or lower for speed)
    print(f"📥 Grabbing video from: {url}")
    ydl_opts = {
        'format': 'mp4[height<=480]', 
        'outtmpl': video_filename,
        'overwrites': True
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    # 2. Upload to Gemini
    print("🚀 Uploading to V-SENSE brain...")
    video_file = client.files.upload(file=video_filename)
    
    # 3. Wait for Gemini to "watch" the video
    while video_file.state.name == "PROCESSING":
        print(".", end="", flush=True)
        time.sleep(2)
        video_file = client.files.get(name=video_file.name)
    
    if video_file.state.name == "FAILED":
        print("❌ Video processing failed!")
        return

    # 4. Start the Conversation
    print("\n✅ Video Ready. Starting Analysis...")
    chat = client.chats.create(model="gemini-3.1-flash-lite-preview")

    # The Prompt for the transcript and summary
    prompt = "Please act as V-SENSE AI. First, provide a complete transcript of this video. Then, give me a 3-bullet point summary of the main events."
    
    response = chat.send_message(message=[prompt, video_file])
    print(f"\n🤖 V-SENSE:\n{response.text}")

    # 5. The "Chat Box" loop
    print("\n--- 🟢 CHAT ACTIVE: Ask anything (type 'exit' to quit) ---")
    while True:
        user_query = input("👤 YOU: ")
        if user_query.lower() in ['exit', 'quit']:
            break
        
        response = chat.send_message(message=user_query)
        print(f"\n🤖 V-SENSE: {response.text}\n")

if __name__ == "__main__":
    # Test link - You can change this!
    start_v_sense_chat("https://www.youtube.com/watch?v=9hE5-98ZeCg")