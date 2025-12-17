import yt_dlp
import re

def extract_video_id(input_str: str) -> str:
    """
    Agar input:
    - to'liq YouTube URL bo'lsa → VIDEO_ID ajratadi
    - faqat VIDEO_ID bo'lsa → o'zini qaytaradi
    """
    # To'g'ridan-to'g'ri VIDEO_ID bo'lishi mumkin (11 belgi)
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", input_str):
        return input_str

    patterns = [
        r"youtu\.be/([A-Za-z0-9_-]{11})",
        r"v=([A-Za-z0-9_-]{11})",
        r"shorts/([A-Za-z0-9_-]{11})",
    ]

    for pattern in patterns:
        match = re.search(pattern, input_str)
        if match:
            return match.group(1)

    raise ValueError("VIDEO_ID topilmadi. URL yoki ID noto‘g‘ri.")


def build_youtube_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"

def download_youtube_video(input_value: str):
    video_id = extract_video_id(input_value)
    url = build_youtube_url(video_id)

    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'outtmpl': '%(title)s.%(ext)s',
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

download_youtube_video(
    "https://www.youtube.com/shorts/uMqpSguHJzc"
)
