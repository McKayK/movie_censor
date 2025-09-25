# import os
# import re
# import subprocess
# from pathlib import Path
# from pydub import AudioSegment
# from faster_whisper import WhisperModel

# # # === CONFIG ===
# ORIGINAL_VIDEO = "This.Is.Spinal.Tap.1984.1080p.BluRay.DTS.5.1.x264-CtrlHD.mkv"  # just change this
# EXTRACTED_AUDIO = "original_audio.mp3"
# CHUNK_DIR = "chunks"
# CENSORED_DIR = "censored_chunks"
# OUTPUT_DIR = "output"
# FINAL_OUTPUT = "final_censored_audio.mp3"
# CHUNK_LENGTH = 600  # seconds
# WHISPER_MODEL_SIZE = "small"

# FORCE_SPLIT = False
# FORCE_CENSOR = False

# # === SETUP ===
# os.makedirs(CHUNK_DIR, exist_ok=True)
# os.makedirs(CENSORED_DIR, exist_ok=True)
# os.makedirs(OUTPUT_DIR, exist_ok=True)

# # === F-WORD REGEX ===
# FWORD_PATTERN = re.compile(r"(f[u*#@]?[cC][kK](ing|in|ed|er|ers|s|'s)?|motherf[u*#@]?[cC][kK])", re.IGNORECASE)

# # === FUNCTIONS ===

# def extract_audio_from_video(video_file, audio_file):
#     video_file = Path(video_file).resolve()
#     audio_file = Path(audio_file).resolve()
#     print(f"🎥 Extracting audio from video: {video_file.name}")
#     subprocess.run([
#         "ffmpeg", "-i", str(video_file), "-vn", "-c:a", "libmp3lame", "-q:a", "4", str(audio_file)
#     ], check=True)


# def split_audio_ffmpeg(input_path, chunk_dir, chunk_length):
#     input_path = Path(input_path).resolve()
#     print("🔪 Splitting audio into chunks...")
#     subprocess.run([
#         "ffmpeg", "-i", str(input_path),
#         "-f", "segment", "-segment_time", str(chunk_length),
#         "-c", "copy", str(Path(chunk_dir) / "chunk_%03d.mp3")
#     ], check=True)
#     return sorted(Path(chunk_dir).glob("chunk_*.mp3"))


# def censor_chunks(chunks):
#     print("🧠 Loading Whisper model...")
#     model = WhisperModel(WHISPER_MODEL_SIZE, compute_type="int8", device="cpu")
#     total_fwords = 0

#     for chunk in chunks:
#         censored_path = Path(CENSORED_DIR) / chunk.name
#         if censored_path.exists() and not FORCE_CENSOR:
#             print(f"⏭️ Skipping {chunk.name}, already censored.")
#             continue

#         print(f"🧩 Transcribing {chunk.name}...")
#         segments, _ = model.transcribe(str(chunk.resolve()), beam_size=1, word_timestamps=True)
#         audio = AudioSegment.from_file(chunk)

#         for segment in segments:
#             words = segment.words
#             i = 0
#             while i < len(words):
#                 current = words[i]
#                 word = re.sub(r"[^\w]+", "", current.word.lower())
#                 match = None
#                 start_ms = None
#                 end_ms = None
#                 prev_end = words[i-1].end if i > 0 else None
#                 next_start = words[i+1].start if i + 1 < len(words) else None

#                 if FWORD_PATTERN.search(word):
#                     start_time = current.start if prev_end is None else current.start - (current.start - prev_end)/2
#                     end_time = current.end if next_start is None else current.end + (next_start - current.end)/2
#                     match, i = word, i + 1
#                 else:
#                     i += 1

#                 if match:
#                     start_ms = max(0, int(start_time * 1000))
#                     end_ms = min(len(audio), int(end_time * 1000))
#                     audio = audio[:start_ms] + AudioSegment.silent(duration=end_ms - start_ms) + audio[end_ms:]
#                     print(f"🚫 Censored '{match}' at {chunk.name} [{start_ms/1000:.2f}s - {end_ms/1000:.2f}s]")
#                     total_fwords += 1

#         audio.export(censored_path, format="mp3")

#     print(f"\n🚫 Total F-words censored: {total_fwords}")
#     return total_fwords


# def merge_chunks_to_mp3(output_path):
#     chunk_dir = Path(CENSORED_DIR)
#     output_path = Path(output_path).resolve()
#     list_file = Path(OUTPUT_DIR) / "file_list.txt"

#     chunk_files = sorted(chunk_dir.glob("*.mp3"))
#     if not chunk_files:
#         print("❌ No censored chunks found to merge.")
#         return

#     # create file list for ffmpeg
#     with open(list_file, "w", encoding="utf-8") as f:
#         for file in chunk_files:
#             f.write(f"file '{file.resolve().as_posix()}'\n")

#     print("📦 Merging chunks...")
#     subprocess.run([
#         "ffmpeg", "-f", "concat", "-safe", "0",
#         "-i", str(list_file),
#         "-c", "copy", str(output_path)
#     ], check=True)
#     print(f"✅ Merged output saved to {output_path}")


# # === MAIN ===
# if __name__ == "__main__":
#     extract_audio_from_video(ORIGINAL_VIDEO, EXTRACTED_AUDIO)

#     if FORCE_SPLIT or not any(Path(CHUNK_DIR).glob("chunk_*.mp3")):
#         chunks = split_audio_ffmpeg(EXTRACTED_AUDIO, CHUNK_DIR, CHUNK_LENGTH)
#     else:
#         chunks = sorted(Path(CHUNK_DIR).glob("chunk_*.mp3"))
#         print("🔪 Skipping splitting, chunks already exist.")

#     censor_chunks(chunks)

#     merge_chunks_to_mp3(Path(OUTPUT_DIR) / FINAL_OUTPUT)

#     print("\n✅ Movie audio censorship complete!")


import os
import subprocess
from pathlib import Path

# === CONFIG ===
ORIGINAL_VIDEO = "This.Is.Spinal.Tap.1984.1080p.BluRay.DTS.5.1.x264-CtrlHD.mkv"  # original video file
CENSORED_AUDIO = "output/final_censored_audio.mp3"  # your already censored audio
OUTPUT_DIR = "output"
FINAL_VIDEO = "SpinalTap_Censored.mkv"  # final output filename

# === SETUP ===
os.makedirs(OUTPUT_DIR, exist_ok=True)

def merge_audio_with_video(original_video, censored_audio, output_video):
    original_video = Path(original_video).resolve()
    censored_audio = Path(censored_audio).resolve()
    output_video = Path(OUTPUT_DIR) / output_video
    
    if not original_video.exists():
        raise FileNotFoundError(f"Original video not found: {original_video}")
    if not censored_audio.exists():
        raise FileNotFoundError(f"Censored audio not found: {censored_audio}")
    
    print(f"🎬 Merging censored audio with video into {output_video}...")
    
    subprocess.run([
        "ffmpeg",
        "-i", str(original_video),
        "-i", str(censored_audio),
        "-c:v", "copy",    # keep original video
        "-map", "0:v:0",   # take video from original file
        "-map", "1:a:0",   # take audio from censored audio
        "-y",              # overwrite if exists
        str(output_video)
    ], check=True)
    
    print(f"✅ Final censored video saved to {output_video}")

# === MAIN ===
if __name__ == "__main__":
    merge_audio_with_video(ORIGINAL_VIDEO, CENSORED_AUDIO, FINAL_VIDEO)
