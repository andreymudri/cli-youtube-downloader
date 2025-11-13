# download musics

Small script to download audio from YouTube (via yt-dlp) and convert to MP3.

## Requirements

- Python 3.10+ (or any modern Python 3)
- ffmpeg (for audio conversion)
- Python dependencies in `requirements.txt` (install with pip)

To install Python deps:

```pwsh
python -m pip install -r requirements.txt
```

`requirements.txt` contains:

- yt-dlp

## ffmpeg

The script will try to locate `ffmpeg`/`ffprobe` on your PATH. If not found it uses a default fallback path:

- Default fallback: `C:\\ffmpeg\\bin`

You can explicitly set the ffmpeg location with the `--ffmpeg-location` option (either the folder containing the executables or the `bin` subfolder):

```pwsh
python "download musics.py" --ffmpeg-location "C:\\ffmpeg\\bin" -f house.txt
```

## Basic usage

Download a single video or playlist URL:

```pwsh
python "download musics.py" PLAYLIST_OR_VIDEO_URL
```

Download URLs from a file (`-f` / `--file`) — each non-empty, non-# comment line is treated as a URL:

```pwsh
python "download musics.py" -f house.txt
```

When you pass `-f house.txt` the script will create a subfolder named after the file (filename without extension) inside the output folder and place downloads there. Example:

- Input file: `house.txt`
- Downloads go to: `downloaded-yt/house/` (or `-o <output>/house/` if you set `-o`)

This makes it easy to keep playlists/lists separated by their source file.

## Options / flags

- `-f`, `--file` FILE	Read URLs from FILE (one per line). If used, downloads go into a subfolder named after FILE (basename without extension).
- `-o`, `--output` DIR	Output folder (default: `downloaded-yt`).
- `-q`, `--quality` INT	MP3 bitrate (default: 192).
- `--ffmpeg-location` PATH	Path to ffmpeg/ffprobe executable or folder (default: `C:\\ffmpeg\\bin`).
- `--no-playlist` 	Do not download playlists; download only individual videos when given a playlist URL. By default, playlists are allowed.

Example (download playlist and save into `downloaded-yt/house/`):

```pwsh
python "download musics.py" -f house.txt
```

Example (skip playlists and download only videos if a playlist URL is provided):

```pwsh
python "download musics.py" --no-playlist PLAYLIST_URL
```

## Notes and edge cases

- If you provide both positional URLs and `-f`, the script appends both sets of URLs. When `-f` is present the output directory is set to the file-derived subfolder.
- If `--ffmpeg-location` is provided it will be used as-is. The script checks for `ffmpeg` and `ffprobe` in the provided folder and also in a `bin` subfolder (common on Windows builds).
- If you want per-file playlist behavior (e.g., some files should disable playlist download), we can add a convention to indicate that in the file or add per-file flags.

## Troubleshooting

- "Warning: ffmpeg and/or ffprobe not found in PATH" — either install ffmpeg or pass `--ffmpeg-location C:\\path\\to\\ffmpeg`.
- If downloads are skipped, check `downloaded-yt/downloaded-yt-archive.txt` inside the specific output folder — the script uses an archive file to avoid re-downloading.

## License & disclaimers

This is a simple utility for personal use. Be mindful of YouTube's terms of service and copyright laws when downloading content.
