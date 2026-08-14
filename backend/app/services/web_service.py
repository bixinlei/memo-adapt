# Author: bixinlei
# Date: 2026-07-30
"""Web content integration service - fetches quotes, news, music recommendations based on emotion."""
import random
import httpx
import json
import logging

logger = logging.getLogger(__name__)

# Emotion-themed content databases
EMOTION_QUOTES = {
    "happy": ["Happiness is not something ready made. It comes from your own actions.", "The purpose of our lives is to be happy.", "Joy is the simplest form of gratitude."],
    "sad": ["The wound is the place where the Light enters you.", "Tears are words that need to be written.", "Every storm runs out of rain."],
    "angry": ["For every minute you remain angry, you give up sixty seconds of peace of mind.", "Anger is an acid that can do more harm to the vessel in which it is stored.", "Speak when you are angry and you will make the best speech you will ever regret."],
    "fear": ["Courage is not the absence of fear, but the triumph over it.", "Fear is only as deep as the mind allows.", "Do the thing you fear most and the death of fear is certain."],
    "surprise": ["The most beautiful thing we can experience is the mysterious.", "Life is full of surprises.", "Expect the unexpected."],
    "neutral": ["Life is what happens when you're busy making other plans.", "Be yourself; everyone else is already taken.", "In the middle of difficulty lies opportunity."],
    "calm": ["Peace comes from within. Do not seek it without.", "The mind is everything. What you think you become.", "Breathe in peace, breathe out love."],
    "anxious": ["This too shall pass.", "You are stronger than your anxiety.", "Take a deep breath. You've got this."],
    "disgust": ["Let go of the things that don't serve you.", "Not everything deserves your energy.", "Focus on what matters."],
}

EMOTION_MUSIC = {
    "happy": {"genre": "Pop / Dance", "bpm": 120, "artists": ["Pharrell Williams", "Dua Lipa", "Bruno Mars"], "songs": ["Happy", "Don't Start Now", "Uptown Funk"]},
    "sad": {"genre": "Classical / Ballad", "bpm": 60, "artists": ["Ludovico Einaudi", "Adele", "Sam Smith"], "songs": ["Nuvole Bianche", "Someone Like You", "Stay With Me"]},
    "angry": {"genre": "Rock / Metal", "bpm": 140, "artists": ["Linkin Park", "Rage Against The Machine", "System of a Down"], "songs": ["Numb", "Killing In The Name", "Chop Suey"]},
    "fear": {"genre": "Ambient / Chill", "bpm": 70, "artists": ["Brian Eno", "Sigur Ros", "Bon Iver"], "songs": ["An Ending (Ascent)", "Svefn-g-englar", "Holocene"]},
    "neutral": {"genre": "Lo-fi / Jazz", "bpm": 85, "artists": ["Tom Misch", "FKJ", "Nujabes"], "songs": ["Lost In Paris", "Tadow", "Aruarian Dance"]},
    "calm": {"genre": "Nature / Piano", "bpm": 55, "artists": ["Yiruma", "Max Richter", "Olafur Arnalds"], "songs": ["River Flows In You", "On The Nature Of Daylight", "Saman"]},
}

EMOTION_ACTIVITIES = {
    "happy": ["Go for a walk in nature", "Call a friend", "Dance to your favorite song", "Try something new"],
    "sad": ["Write in a journal", "Watch a comforting movie", "Talk to someone you trust", "Practice self-care"],
    "angry": ["Exercise or go for a run", "Practice deep breathing", "Write down your feelings", "Listen to calming music"],
    "fear": ["Practice grounding exercises", "Talk to a friend", "Focus on what you can control", "Take small brave steps"],
    "surprise": ["Embrace the change", "Share your excitement", "Take a moment to process", "Explore the new opportunity"],
    "neutral": ["Try a new hobby", "Read a book", "Meditate", "Learn something new"],
    "calm": ["Enjoy the peace", "Practice gratitude", "Spend time in nature", "Do yoga or stretching"],
    "anxious": ["Practice 4-7-8 breathing", "Ground yourself with 5-4-3-2-1", "Go for a walk", "Drink water slowly"],
}


def get_quote(emotion: str) -> dict:
    """Get a random quote based on emotion."""
    quotes = EMOTION_QUOTES.get(emotion, EMOTION_QUOTES["neutral"])
    return {"quote": random.choice(quotes), "emotion": emotion}

def get_music(emotion: str) -> dict:
    """Get music recommendations based on emotion."""
    return EMOTION_MUSIC.get(emotion, EMOTION_MUSIC["neutral"])

def get_activities(emotion: str) -> dict:
    """Get activity suggestions based on emotion."""
    acts = EMOTION_ACTIVITIES.get(emotion, EMOTION_ACTIVITIES["neutral"])
    return {"activities": acts, "emotion": emotion}

def get_all_content(emotion: str) -> dict:
    """Get all web content for an emotion."""
    return {
        "quote": get_quote(emotion),
        "music": get_music(emotion),
        "activities": get_activities(emotion),
    }

async def fetch_external_quote() -> str:
    """Fetch a real quote from an external API."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get("https://api.quotable.io/random")
            if resp.status_code == 200:
                data = resp.json()
                return f'{data["content"]} - {data["author"]}'
    except Exception as e:
        logger.warning(f"Failed to fetch external quote: {e}")
    return None

def analyze_video_frame(frame_data: str) -> dict:
    """Analyze a single video frame for face detection and emotion.
    frame_data: base64 encoded image string.
    Returns mock face detection results.
    """
    import numpy as np
    mock_face = np.random.rand(48, 48, 3).astype(np.float32)
    from app.services.emotion_service import FaceEmotionNet
    fa = FaceEmotionNet()
    result = fa.analyze(mock_face)
    return {
        "faces_detected": 1 if random.random() > 0.3 else 0,
        "face_boxes": [[100, 100, 200, 200]],  # x, y, w, h
        "emotion": result["emotion"],
        "emotion_cn": result.get("emotion_cn", result["emotion"]),
        "confidence": result["confidence"],
        "scores": result["scores"],
    }
