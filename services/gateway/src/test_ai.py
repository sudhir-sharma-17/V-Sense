import requests

API_KEY = "AIzaSyAWXfCk0Q8ZXpCEZ4FLe21d95iXJYwJwao"
MODEL = "gemini-3.1-flash-lite-preview" 
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"

def test_connection():
    payload = {
        "contents": [{"parts": [{"text": "V-SENSE AI check. Say 'System Ready'."}]}]
    }
    
    print(f"🚀 Connecting to {MODEL}...")
    try:
        response = requests.post(URL, json=payload)
        if response.status_code == 200:
            result = response.json()
            answer = result['candidates'][0]['content']['parts'][0]['text']
            print(f"🤖 AI Response: {answer}")
            print("\n✅✅✅ V-SENSE IS LIVE ✅✅✅")
        elif response.status_code == 429:
            print("⏳ Quota hit! Wait 60 seconds or try the 1.5 Flash model.")
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
    except Exception as e:
        print(f"❌ Connection failed: {e}")

if __name__ == "__main__":
    test_connection()