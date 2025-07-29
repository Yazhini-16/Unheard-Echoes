from flask import Flask, render_template, request, redirect, session
from textblob import TextBlob
import json
import os
import requests
import uuid
import random

app = Flask(__name__)
app.secret_key = str(uuid.uuid4())

DATA_FILE = 'data.json'


def load_posts():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)


def save_post(entry):
    posts = load_posts()
    posts.insert(0, entry)
    with open(DATA_FILE, 'w') as f:
        json.dump(posts, f, indent=4)


def analyze_mood(text):
    from textblob import TextBlob

    text = text.lower()
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity

    # Keyword-based tags (feel free to expand)
    mood_keywords = {
        "sad": [
            "sad", "lonely", "cry", "depressed", "upset", "blue", "empty",
            "abandoned", "worthless"
        ],
        "angry":
        ["angry", "mad", "furious", "rage", "annoyed", "hate", "explode"],
        "anxious": [
            "anxious", "worried", "nervous", "panic", "stress", "overwhelmed",
            "fear"
        ],
        "romantic": [
            "love", "crush", "romantic", "heart", "date", "miss", "affection",
            "valentine"
        ],
        "calm": [
            "peaceful", "calm", "serene", "content", "relaxed", "still",
            "gentle", "quiet"
        ],
        "grief":
        ["grief", "loss", "death", "miss", "funeral", "gone", "mourning"],
        "happy": [
            "happy", "joy", "excited", "grateful", "laugh", "sunshine",
            "cheerful", "smile"
        ],
        "existential": [
            "lost", "meaning", "confused", "what's the point",
            "nothing matters", "empty"
        ],
        "tired": [
            "tired", "exhausted", "drained", "fatigued", "sleepy", "burnout",
            "lazy"
        ],
        "stressed": [
            "stressed", "pressure", "tense", "deadline", "burning out",
            "overload"
        ]
    }

    # First, check for keyword matches
    for mood, keywords in mood_keywords.items():
        if any(word in text for word in keywords):
            return mood.capitalize()

    # Fallback to polarity-based classification with some variety
    mood_variations = {
        "positive": ["Happy", "Hopeful", "Content", "Optimistic"],
        "neutral": ["Numb", "Contemplative", "Reflective", "Pensive"],
        "negative": ["Sad", "Melancholy", "Heavy", "Downcast"]
    }

    if polarity >= 0.5:
        return random.choice(mood_variations["positive"])
    elif 0.2 <= polarity < 0.5:
        return random.choice(mood_variations["positive"][:2])  # Happy or Hopeful
    elif -0.2 <= polarity < 0.2:
        return random.choice(mood_variations["neutral"])
    elif -0.5 < polarity < -0.2:
        return "Anxious"
    else:
        return random.choice(mood_variations["negative"])


def get_comfort_quote(mood):
    try:
        print(f"\n📤 Getting quote from ZenQuotes API...")

        response = requests.get("https://zenquotes.io/api/random")
        print(f"🔁 Status: {response.status_code}")

        if response.status_code == 200:
            result = response.json()
            quote = result[0]['q'] + " — " + result[0]['a']
            print(f"✅ AI Quote: {quote}")
            return quote

    except Exception as e:
        print("❌ Error fetching quote:", e)

    return "🧠 Even when tech fails, your emotions are valid. Try again soon."


def get_varied_playlist_for_mood(mood):
    """Get varied playlist suggestions based on detected mood"""
    
    # Define playlist variations for each mood type
    mood_playlist_variations = {
        "sad": [
            {"spotify": "sad songs", "youtube": "melancholic music"},
            {"spotify": "heartbreak playlist", "youtube": "emotional ballads"},
            {"spotify": "rainy day vibes", "youtube": "sad indie music"},
            {"spotify": "crying songs", "youtube": "slow sad songs"},
            {"spotify": "breakup music", "youtube": "depressing music playlist"},
            {"spotify": "melancholy hits", "youtube": "tearjerker songs"},
            {"spotify": "somber acoustic", "youtube": "sad piano music"}
        ],
        "angry": [
            {"spotify": "rock music", "youtube": "angry music"},
            {"spotify": "metal playlist", "youtube": "aggressive songs"},
            {"spotify": "punk rock", "youtube": "hard rock music"},
            {"spotify": "intense music", "youtube": "rage playlist"},
            {"spotify": "heavy music", "youtube": "fury songs"},
            {"spotify": "hardcore beats", "youtube": "aggressive rap"},
            {"spotify": "thrash metal", "youtube": "screamo music"}
        ],
        "anxious": [
            {"spotify": "calming music", "youtube": "anxiety relief music"},
            {"spotify": "peaceful songs", "youtube": "relaxing playlist"},
            {"spotify": "meditation music", "youtube": "soothing sounds"},
            {"spotify": "ambient music", "youtube": "calm instrumental"},
            {"spotify": "zen playlist", "youtube": "stress relief music"},
            {"spotify": "nature sounds", "youtube": "peaceful meditation"},
            {"spotify": "deep relaxation", "youtube": "calming piano"}
        ],
        "romantic": [
            {"spotify": "love songs", "youtube": "romantic music"},
            {"spotify": "valentine hits", "youtube": "love ballads"},
            {"spotify": "romantic indie", "youtube": "couple songs"},
            {"spotify": "date night music", "youtube": "romantic classics"},
            {"spotify": "love acoustic", "youtube": "intimate songs"},
            {"spotify": "wedding songs", "youtube": "romantic piano"}
        ],
        "calm": [
            {"spotify": "peaceful vibes", "youtube": "calm music"},
            {"spotify": "serene sounds", "youtube": "tranquil playlist"},
            {"spotify": "mindful music", "youtube": "peaceful instrumental"},
            {"spotify": "gentle acoustic", "youtube": "soft background music"},
            {"spotify": "meditation sounds", "youtube": "zen relaxation"},
            {"spotify": "quiet moments", "youtube": "gentle piano"}
        ],
        "grief": [
            {"spotify": "healing music", "youtube": "comfort songs"},
            {"spotify": "memorial songs", "youtube": "grieving playlist"},
            {"spotify": "loss and healing", "youtube": "mourning music"},
            {"spotify": "remembrance music", "youtube": "therapeutic songs"},
            {"spotify": "comfort playlist", "youtube": "healing ballads"}
        ],
        "happy": [
            {"spotify": "happy hits", "youtube": "upbeat music"},
            {"spotify": "feel good songs", "youtube": "cheerful playlist"},
            {"spotify": "uplifting music", "youtube": "positive vibes"},
            {"spotify": "celebration playlist", "youtube": "joyful songs"},
            {"spotify": "energetic music", "youtube": "happy dance music"},
            {"spotify": "sunshine vibes", "youtube": "good mood music"},
            {"spotify": "party playlist", "youtube": "uplifting pop"}
        ],
        "existential": [
            {"spotify": "deep thoughts", "youtube": "philosophical music"},
            {"spotify": "contemplative songs", "youtube": "existential playlist"},
            {"spotify": "meaning of life", "youtube": "deep indie music"},
            {"spotify": "philosophical rock", "youtube": "thought provoking songs"},
            {"spotify": "soul searching", "youtube": "introspective music"}
        ],
        "tired": [
            {"spotify": "sleepy songs", "youtube": "relaxing sleep music"},
            {"spotify": "bedtime playlist", "youtube": "drowsy vibes"},
            {"spotify": "lo-fi sleep", "youtube": "peaceful night sounds"},
            {"spotify": "rest music", "youtube": "sleepy acoustic"},
            {"spotify": "dream sounds", "youtube": "lullaby playlist"}
        ],
        "stressed": [
            {"spotify": "stress relief", "youtube": "calming music"},
            {"spotify": "pressure release", "youtube": "relaxation sounds"},
            {"spotify": "burnout recovery", "youtube": "stress free music"},
            {"spotify": "tension relief", "youtube": "peaceful vibes"},
            {"spotify": "anxiety relief", "youtube": "soothing playlist"}
        ],
        "hopeful": [
            {"spotify": "hopeful songs", "youtube": "optimistic music"},
            {"spotify": "inspiring playlist", "youtube": "uplifting vibes"},
            {"spotify": "positive energy", "youtube": "motivational songs"},
            {"spotify": "encouraging music", "youtube": "hope and dreams"}
        ],
        "content": [
            {"spotify": "content vibes", "youtube": "satisfied mood"},
            {"spotify": "peaceful happiness", "youtube": "gentle joy"},
            {"spotify": "satisfied sounds", "youtube": "comfortable music"}
        ],
        "optimistic": [
            {"spotify": "optimistic hits", "youtube": "positive thinking"},
            {"spotify": "bright future", "youtube": "hopeful music"},
            {"spotify": "sunny disposition", "youtube": "upbeat optimism"}
        ],
        "numb": [
            {"spotify": "emotional awakening", "youtube": "feeling music"},
            {"spotify": "gentle revival", "youtube": "soft emotional songs"},
            {"spotify": "awakening playlist", "youtube": "contemplative music"},
            {"spotify": "quiet reflection", "youtube": "introspective sounds"},
            {"spotify": "emotional healing", "youtube": "therapeutic playlist"}
        ],
        "contemplative": [
            {"spotify": "deep thinking", "youtube": "reflective music"},
            {"spotify": "thoughtful sounds", "youtube": "contemplative piano"},
            {"spotify": "introspective vibes", "youtube": "meditative playlist"}
        ],
        "reflective": [
            {"spotify": "reflection time", "youtube": "thoughtful music"},
            {"spotify": "looking back", "youtube": "reflective songs"},
            {"spotify": "memory lane", "youtube": "nostalgic playlist"}
        ],
        "pensive": [
            {"spotify": "pensive moods", "youtube": "thoughtful sounds"},
            {"spotify": "deep reflection", "youtube": "contemplative music"},
            {"spotify": "quiet thoughts", "youtube": "pensive piano"}
        ],
        "melancholy": [
            {"spotify": "melancholy vibes", "youtube": "bittersweet music"},
            {"spotify": "wistful songs", "youtube": "melancholic playlist"},
            {"spotify": "bittersweet moments", "youtube": "nostalgic sadness"}
        ],
        "heavy": [
            {"spotify": "heavy emotions", "youtube": "intense feelings"},
            {"spotify": "emotional weight", "youtube": "deep emotional songs"},
            {"spotify": "processing pain", "youtube": "heavy heart music"},
            {"spotify": "emotional release", "youtube": "cathartic playlist"}
        ],
        "downcast": [
            {"spotify": "downcast moods", "youtube": "low spirit music"},
            {"spotify": "gentle sadness", "youtube": "soft melancholy"},
            {"spotify": "quiet sorrow", "youtube": "subdued emotions"}
        ]
    }
    
    # Get variations for the mood, fallback to generic if not found
    mood_lower = mood.lower()
    variations = mood_playlist_variations.get(mood_lower, [
        {"spotify": "chill music", "youtube": "relaxing playlist"},
        {"spotify": "indie music", "youtube": "alternative songs"},
        {"spotify": "ambient sounds", "youtube": "peaceful music"},
        {"spotify": "lo-fi beats", "youtube": "study music"},
        {"spotify": "acoustic songs", "youtube": "gentle music"}
    ])
    
    # Choose a random variation
    chosen_variation = random.choice(variations)
    
    spotify = f"https://open.spotify.com/search/{chosen_variation['spotify'].replace(' ', '%20')}"
    youtube = f"https://www.youtube.com/results?search_query={chosen_variation['youtube'].replace(' ', '+')}"
    
    return {"spotify": spotify, "youtube": youtube}


def get_media_links_from_ai(user_message):
    try:
        HF_API_KEY = os.getenv('HF_API_KEY')
        if not HF_API_KEY:
            print("❌ Hugging Face API key missing.")
            # Get mood from user message and return varied playlist
            mood = analyze_mood(user_message)
            return get_varied_playlist_for_mood(mood)

        api_url = "https://api-inference.huggingface.co/models/j-hartmann/emotion-english-distilroberta-base"

        response = requests.post(
            api_url,
            headers={"Authorization": f"Bearer {HF_API_KEY}"},
            json={"inputs": user_message})

        if response.status_code == 200:
            result = response.json()
            # Choose emotion with highest score
            top_emotion = sorted(result[0],
                                 key=lambda x: x['score'],
                                 reverse=True)[0]['label']
            print("🧠 Emotion Label:", top_emotion)

            # Map AI emotions to our mood system
            emotion_to_mood_map = {
                "sadness": "sad",
                "joy": "happy", 
                "anger": "angry",
                "fear": "anxious",
                "surprise": "hopeful",
                "disgust": "numb"
            }
            
            mapped_mood = emotion_to_mood_map.get(top_emotion.lower(), top_emotion.lower())
            return get_varied_playlist_for_mood(mapped_mood)

        print("❌ AI keyword generation failed:", response.text)
    except Exception as e:
        print("❌ Error in media keyword generation:", e)

    # Fallback: get mood from user message and return varied playlist
    mood = analyze_mood(user_message)
    return get_varied_playlist_for_mood(mood)


@app.route('/', methods=['GET', 'POST'])
def index():
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())

    if request.method == 'POST':
        message = request.form['message']
        mood = analyze_mood(message)
        quote = get_comfort_quote(mood)
        media = get_media_links_from_ai(message)

        entry = {
            'text': message,
            'mood': mood,
            'quote': quote,
            'media': media,
            'user_id': session['user_id']
        }

        save_post(entry)
        return redirect('/')

    posts = load_posts()
    latest_post = posts[0] if posts else None
    return render_template('index.html', post=latest_post)


@app.route('/activities')
def activities():
    return render_template('activities.html')



@app.route("/games")
def games():
    posts = load_posts()
    latest_post = posts[0] if posts else None
    mood = latest_post['mood'] if latest_post else "Numb"

    # Load games from JSON file
    try:
        with open('games_by_mood.json', 'r') as f:
            mood_games_data = json.load(f)
        selected_games = mood_games_data.get(mood, [])
    except FileNotFoundError:
        print("❌ games_by_mood.json not found")
        selected_games = []
    except json.JSONDecodeError:
        print("❌ Error reading games_by_mood.json")
        selected_games = []

    return render_template("games.html", mood=mood, games=selected_games)



if __name__ == '__main__':
    app.run(debug=True)
