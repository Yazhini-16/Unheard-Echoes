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


def get_varied_playlist_for_mood(mood, language="english"):
    """Get varied playlist suggestions based on detected mood and language"""

    mood_playlist_variations = {
        # Add basic moods that fallback to english if language not found
        "joyful": {"english": [{"spotify": "joyful music", "youtube": "joyful songs"}]},
        "melancholy": {"english": [{"spotify": "melancholy music", "youtube": "melancholy songs"}]},
        "angry": {"english": [{"spotify": "angry music", "youtube": "angry songs"}]},
        "anxious": {"english": [{"spotify": "calming music", "youtube": "anxiety relief"}]},
        "romantic": {"english": [{"spotify": "love songs", "youtube": "romantic music"}]},
        "calm": {"english": [{"spotify": "peaceful music", "youtube": "calm sounds"}]},
        "sad": {"english": [
            {"spotify": "sadness music", "youtube": "sadness music playlist"},
            {"spotify": "rainy day vibes", "youtube": "sad indie music"},
            {"spotify": "breakup music", "youtube": "depressing music playlist"},
            {"spotify": "heartbreak playlist", "youtube": "emotional ballads"},
            {"spotify": "crying songs", "youtube": "slow sad songs"}
        ]},
        "happy": {"english": [
            {"spotify": "joy music", "youtube": "joy music playlist"},
            {"spotify": "upbeat music", "youtube": "happy songs"},
            {"spotify": "feel good music", "youtube": "uplifting playlist"}
        ]},
        "tired": {"english": [{"spotify": "relaxing music", "youtube": "chill music for rest"}]},
        "stressed": {"english": [{"spotify": "stress relief music", "youtube": "calming music for stress"}]},
        "lonely": {"english": [{"spotify": "comfort music", "youtube": "songs for loneliness"}]},
        "grief": {"english": [{"spotify": "healing music", "youtube": "grief support music"}]},
        "existential": {"english": [{"spotify": "contemplative music", "youtube": "philosophical music"}]},
        "numb": {"english": [{"spotify": "neutral music", "youtube": "neutral music playlist"}]},
        "heavy": {"english": [{"spotify": "healing music", "youtube": "music for heavy feelings"}]},
        "hopeful": {"english": [{"spotify": "hopeful music", "youtube": "inspiring songs"}]},
        "downcast": {"english": [{"spotify": "melancholy music", "youtube": "melancholy songs"}]}
    }

    # Get variations for the mood and language
    mood_key = mood.lower()

    # Find the best matching mood (try exact match first, then partial)
    mood_variations = None
    if mood_key in mood_playlist_variations:
        mood_variations = mood_playlist_variations[mood_key]
    else:
        # Try to find partial matches for similar moods
        for key in mood_playlist_variations:
            if key in mood_key or mood_key in key:
                mood_variations = mood_playlist_variations[key]
                break

    # If no mood match found, default to sad/happy based on sentiment
    if not mood_variations:
        if any(word in mood_key for word in ['sad', 'down', 'heavy', 'heart', 'depress']):
            mood_variations = mood_playlist_variations['sad']
        else:
            mood_variations = mood_playlist_variations['happy']

    # Get language-specific variations, fallback to english
    language_variations = mood_variations.get(language, mood_variations.get('english', [
        {"spotify": "chill music", "youtube": "relaxing playlist"}
    ]))

    # Choose a random variation
    chosen_variation = random.choice(language_variations)

    spotify = f"https://open.spotify.com/search/{chosen_variation['spotify'].replace(' ', '%20')}"
    youtube = f"https://www.youtube.com/results?search_query={chosen_variation['youtube'].replace(' ', '+')}"

    print(f"🎵 Playlist suggestion for {mood} in {language}: {chosen_variation['spotify']}")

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
        
        # Try exact match first
        selected_games = mood_games_data.get(mood, [])
        
        # If no exact match, try to map similar moods
        if not selected_games:
            mood_mappings = {
                "Melancholy": "Sad",
                "Content": "Calm", 
                "Optimistic": "Happy",
                "Pensive": "Existential",
                "Reflective": "Existential",
                "Contemplative": "Existential"
            }
            mapped_mood = mood_mappings.get(mood, "Numb")
            selected_games = mood_games_data.get(mapped_mood, [])
            print(f"🔄 Mapped {mood} to {mapped_mood}")
        
        print(f"✅ Loaded {len(selected_games)} games for mood: {mood}")
    except FileNotFoundError:
        print("❌ games_by_mood.json not found")
        selected_games = []
    except json.JSONDecodeError:
        print("❌ Error reading games_by_mood.json")
        selected_games = []

    return render_template("games.html", mood=mood, games=selected_games)



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)