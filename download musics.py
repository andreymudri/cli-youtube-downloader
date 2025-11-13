from __future__ import annotations
import argparse
import os
import sys
import shutil
from typing import List, Any
from yt_dlp import YoutubeDL
from typing import cast

#!/usr/bin/env python3
"""
Download YouTube audio as MP3 into a 'downloaded-yt' folder, named by video title.

Already-downloaded videos are recorded in an archive file inside the output
folder and will be skipped on subsequent runs (no re-download).

Usage:
  python "download musics.py" URL [URL ...]
  python "download musics.py" -f urls.txt
"""

OUTPUT_DIR_DEFAULT = "downloaded-yt"
DEFAULT_FFMPEG_LOCATION = "C:\\ffmpeg\\bin"

def ensure_output_dir(path: str) -> str:
  os.makedirs(path, exist_ok=True)
  return os.path.abspath(path)

def check_ffmpeg(ffmpeg_location: str | None = None) -> bool:
  """Check whether ffmpeg/ffprobe are available.

  If ffmpeg_location is provided, check for executables under that path.
  Returns True when both ffmpeg and ffprobe are available, False otherwise.
  """
  ffmpeg_exec = "ffmpeg"
  ffprobe_exec = "ffprobe"
  if os.name == "nt":
    ffmpeg_exec += ".exe"
    ffprobe_exec += ".exe"

  if ffmpeg_location:
    # if user provided a folder, look for executables there
    ffmpeg_path = os.path.join(ffmpeg_location, ffmpeg_exec)
    ffprobe_path = os.path.join(ffmpeg_location, ffprobe_exec)
    if os.path.isfile(ffmpeg_path) and os.path.isfile(ffprobe_path):
      return True
    # try with an additional 'bin' subfolder which is common on Windows builds
    ffmpeg_path_bin = os.path.join(ffmpeg_location, "bin", ffmpeg_exec)
    ffprobe_path_bin = os.path.join(ffmpeg_location, "bin", ffprobe_exec)
    if os.path.isfile(ffmpeg_path_bin) and os.path.isfile(ffprobe_path_bin):
      return True
    print(
      f"ffmpeg/ffprobe not found under '{ffmpeg_location}'. Provide the folder containing the executables or install ffmpeg."
    )
    return False

  # no location provided: check PATH
  ffmpeg_on_path = shutil.which("ffmpeg") is not None
  ffprobe_on_path = shutil.which("ffprobe") is not None
  if not (ffmpeg_on_path and ffprobe_on_path):
    print("Warning: ffmpeg and/or ffprobe not found in PATH. Audio conversion to mp3 requires ffmpeg.")
    print("You can install ffmpeg or pass --ffmpeg-location C:\\path\\to\\ffmpeg (or ...\\ffmpeg\\bin) to the script.")
    return False
  return True

def read_urls_from_file(path: str) -> List[str]:
  with open(path, "r", encoding="utf-8") as f:
    lines = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
  return lines

def download_audio(urls: List[str], output_dir: str, quality: int = 192, ffmpeg_location: str | None = None, no_playlist: bool = False):
  out_template = os.path.join(output_dir, "%(title)s.%(ext)s")
  # record of downloaded video IDs — yt-dlp will skip entries listed here
  # file contains one video id per line and is created inside the output dir
  archive_file = os.path.join(output_dir, "downloaded-yt-archive.txt")
  ydl_opts: dict[str, Any] = {
    "format": "bestaudio/best",
    "outtmpl": out_template,
    "nopart": True,                # don't use .part files
  "noplaylist": no_playlist,     # allow playlists by default; set True to prevent playlist downloads
    # skip items already in the archive file and avoid overwriting existing files
    "download_archive": archive_file,
    "nooverwrites": True,
    # allow providing a custom ffmpeg location (path to binary or folder)
    **({"ffmpeg_location": ffmpeg_location} if ffmpeg_location else {}),
    "postprocessors": [{
      "key": "FFmpegExtractAudio",
      "preferredcodec": "mp3",
      "preferredquality": str(quality),
    }],
    # keep titles as filenames (yt-dlp will sanitize illegal chars)
    "quiet": False,
    "no_warnings": True,
    "ignoreerrors": True,
  }

  with YoutubeDL(cast(Any, ydl_opts)) as ydl:
    ydl.download(urls)

def parse_args():
  p = argparse.ArgumentParser(description="Download YouTube audio as MP3 into downloaded-yt/")
  p.add_argument("urls", nargs="*", help="YouTube video or playlist URLs")
  p.add_argument("-f", "--file", help="Text file with one URL per line")
  p.add_argument("-o", "--output", default=OUTPUT_DIR_DEFAULT, help="Output folder (default: downloaded-yt)")
  p.add_argument("-q", "--quality", type=int, default=192, help="MP3 bitrate (default: 192)")
  p.add_argument("--no-playlist", dest="no_playlist", action="store_true",
                 help="Do not download playlists; download only individual videos when given a playlist URL.")
  p.add_argument("--ffmpeg-location", default=DEFAULT_FFMPEG_LOCATION, help=f"Path to ffmpeg/ffprobe executable or folder (for example: C:\\ffmpeg or C:\\ffmpeg\\bin). Default: {DEFAULT_FFMPEG_LOCATION}")
  return p.parse_args()

def main():
  args = parse_args()
  urls: List[str] = []

  if args.file:
    if not os.path.isfile(args.file):
      print(f"URL file not found: {args.file}")
      sys.exit(1)
    urls.extend(read_urls_from_file(args.file))

  if args.urls:
    urls.extend(args.urls)

  if not urls:
    print("No URLs provided. Provide one or more URLs as arguments or use -f file.txt")
    sys.exit(1)

  output_dir = ensure_output_dir(args.output)
  # If URLs were read from a file, create a subfolder named after the file
  # (use the filename without extension). Example: -f house.txt -> downloaded-yt/house/
  if args.file:
    file_subfolder = os.path.splitext(os.path.basename(args.file))[0]
    output_dir = ensure_output_dir(os.path.join(output_dir, file_subfolder))
  ffmpeg_ok = check_ffmpeg(args.ffmpeg_location)
  try:
    download_audio(urls, output_dir, quality=args.quality, ffmpeg_location=args.ffmpeg_location, no_playlist=args.no_playlist)
  except KeyboardInterrupt:
    print("\nInterrupted by user.")
  except Exception as e:
    print(f"Error: {e}")
    sys.exit(1)

if __name__ == "__main__":
  main()