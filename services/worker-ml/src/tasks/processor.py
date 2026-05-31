import os
from google.generativeai import configure, GenerativeModel

# This pulls the key you just put in the .env file
configure(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_video_with_gemini(video_path):
    """Simple test to see if Gemini can see the file"""
    model = GenerativeModel('gemini-1.5-flash')
    
    # In a real run, we'd upload the video bytes here
    response = model.generate_content("Please summarize this video data.")
    return response.text

print("AI Worker is initialized and waiting for videos...")