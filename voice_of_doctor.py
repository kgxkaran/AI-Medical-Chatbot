# voice_of_doctor.py
import os
from gtts import gTTS
import subprocess
import platform

def text_to_speech(input_text, output_filepath="final.mp3", play_audio=False):
    """
    Saves TTS to `output_filepath`. Returns the path (so Gradio can use it).
    If play_audio=True, it will try to play locally (useful for testing).
    """
    language = "en"
    tts = gTTS(text=input_text, lang=language, slow=False)
    tts.save(output_filepath)

    if play_audio:
        os_name = platform.system()
        try:
            if os_name == "Darwin":
                subprocess.run(['afplay', output_filepath], check=False)
            elif os_name == "Windows":
                # convert to wav temporarily for SoundPlayer (optional)
                wav_file = output_filepath.replace(".mp3", ".wav")
                subprocess.run(["ffmpeg", "-y", "-i", output_filepath, wav_file], check=False)
                subprocess.run([
                    'powershell', '-c',
                    f'(New-Object Media.SoundPlayer "{wav_file}").PlaySync();'
                ], check=False)
                # optionally remove wav_file after play if you want
            elif os_name == "Linux":
                subprocess.run(['ffplay', '-nodisp', '-autoexit', output_filepath], check=False)
        except Exception as e:
            print(f"[text_to_speech] play error: {e}")

    # IMPORTANT: return filepath for Gradio
    return output_filepath
