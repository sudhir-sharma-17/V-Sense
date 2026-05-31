from faster_whisper import WhisperModel

def transcribe_audio(audio_path):
    # 'base' is fast. 'large-v3' is more accurate but slower.
    model = WhisperModel("base", device="cpu", compute_type="int8")
    
    print("🚀 Starting Transcription...")
    segments, info = model.transcribe(audio_path, beam_size=5)
    
    transcript = []
    for segment in segments:
        transcript.append({
            "start": segment.start,
            "end": segment.end,
            "text": segment.text
        })
    
    print("✅ Transcription Finished!")
    return transcript