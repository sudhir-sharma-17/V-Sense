import cv2
import base64
import requests
import time

API_KEY = "AIzaSyAWXfCk0Q8ZXpCEZ4FLe21d95iXJYwJwao"
MODEL = "gemini-3.1-flash-lite-preview"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

def analyze_video(video_path):
    video = cv2.VideoCapture(video_path)
    base64_frames = []

    while video.isOpened():
        success, frame = video.read()
        if not success:
            break
        

        _, buffer = cv2.imencode(".jpg", cv2.resize(frame, (640, 480)))
        base64_frames.append(base64.b64encode(buffer).decode("utf-8"))
        
        for _ in range(29): video.read()

    video.release()
    print(f"🎞️ Extracted {len(base64_frames)} frames.")

    payload = {
        "contents": [{
            "parts": [
                {"text": "Describe the main activity in this video and list any safety concerns."},
                *[{"inline_data": {"mime_type": "image/jpeg", "data": f}} for f in base64_frames]
            ]
        }]
    }

    print("🧠 Analyzing...")
    response = requests.post(URL, json=payload)
    return response.json()

if __name__ == "__main__":
    res = analyze_video("/app/src/sample_video.mp4")
    print(res['candidates'][0]['content']['parts'][0]['text'])