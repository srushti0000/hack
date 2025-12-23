from flask import Flask, render_template, request, send_file
import os
from streamlit import video
import whisper
from pydub import AudioSegment, silence
from moviepy.video.io.VideoFileClip import VideoFileClip
from moviepy.audio.io.AudioFileClip import AudioFileClip


app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Load Whisper model once
model = whisper.load_model("base")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():  
    file = request.files['video']
    input_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(input_path)

    # Load video
    video = VideoFileClip(input_path)
    audio_path = os.path.join(UPLOAD_FOLDER, "audio.wav")
    video.audio.write_audiofile(audio_path)

    # ASR with Whisper
    result = model.transcribe(audio_path)
    transcript = result['text']

    words = transcript.split()

    # Engagement score
    score = round(min(0.95, len(words) / 100), 2)

    # Simple keyword extraction
    keywords = list(set([w.strip(".,!?").lower() for w in words if len(w) > 5]))[:5]

    # Fake highlight timestamps (for demo)
    highlights = ["00:12 - 00:25", "00:40 - 00:55", "01:10 - 01:30"]

    # AI Edit Plan
    edit_plan = [
        "Remove dead air using VAD",
        "Keep high-energy speech segments",
        "Normalize audio levels",
        "Generate captions from ASR",
        "Export optimized highlight video"
    ]

    # Silence removal
    audio = AudioSegment.from_wav(audio_path)
    chunks = silence.split_on_silence(audio, min_silence_len=800, silence_thresh=-40)
    edited_audio = sum(chunks) if chunks else audio

    edited_audio_path = os.path.join(OUTPUT_FOLDER, "edited.wav")
    edited_audio.export(edited_audio_path, format="wav")

    # Export final video
    edited_video_path = os.path.join(OUTPUT_FOLDER, "edited.mp4")
    new_audio = AudioFileClip(edited_audio_path)
    final = video.set_audio(new_audio)

    final.write_videofile(edited_video_path, codec="libx264", audio_codec="aac")

    return render_template(
        'result.html',
        text=transcript,
        score=score,
        keywords=keywords,
        highlights=highlights,
        edit_plan=edit_plan
    )


    # Extract audio
    video = VideoFileClip(input_path)
    audio_path = os.path.join(UPLOAD_FOLDER, "audio.wav")
    video.audio.write_audiofile(audio_path)

    # Transcription (ASR)
    result = model.transcribe(audio_path)
    transcript = result['text']

    # Simple AI engagement score
    words = transcript.split()
    score = round(min(0.95, len(words) / 100), 2)

    # Silence removal (VAD)
    audio = AudioSegment.from_wav(audio_path)
    chunks = silence.split_on_silence(audio, min_silence_len=800, silence_thresh=-40)

    if chunks:
        edited_audio = sum(chunks)
    else:
        edited_audio = audio

    edited_audio_path = os.path.join(OUTPUT_FOLDER, "edited.wav")
    edited_audio.export(edited_audio_path, format="wav")

    # Replace audio in video and export
    edited_video_path = os.path.join(OUTPUT_FOLDER, "edited.mp4")
    final = video.set_audio(edited_audio_path)
    final.write_videofile(edited_video_path, codec="libx264", audio_codec="aac")

    return render_template('result.html', text=transcript, score=score)

@app.route('/download')
def download():
    return send_file(os.path.join(OUTPUT_FOLDER, "edited.mp4"), as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
