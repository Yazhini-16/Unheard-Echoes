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


def get_media_links_from_ai(user_message):
    try:
        HF_API_KEY = os.getenv('HF_API_KEY')
        if not HF_API_KEY:
            print("❌ Hugging Face API key missing.")
            return {"spotify": "", "youtube": ""}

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

            # Define varied playlist suggestions for each emotion
            playlist_variations = {
                "sadness": [
                    {"spotify": "sad songs", "youtube": "melancholic music"},
                    {"spotify": "heartbreak playlist", "youtube": "emotional ballads"},
                    {"spotify": "rainy day vibes", "youtube": "sad indie music"},
                    {"spotify": "crying songs", "youtube": "slow sad songs"},
                    {"spotify": "breakup music", "youtube": "depressing music playlist"}
                ],
                "joy": [
                    {"spotify": "happy hits", "youtube": "upbeat music"},
                    {"spotify": "feel good songs", "youtube": "cheerful playlist"},
                    {"spotify": "uplifting music", "youtube": "positive vibes"},
                    {"spotify": "celebration playlist", "youtube": "joyful songs"},
                    {"spotify": "energetic music", "youtube": "happy dance music"}
                ],
                "anger": [
                    {"spotify": "rock music", "youtube": "angry music"},
                    {"spotify": "metal playlist", "youtube": "aggressive songs"},
                    {"spotify": "punk rock", "youtube": "hard rock music"},
                    {"spotify": "intense music", "youtube": "rage playlist"},
                    {"spotify": "heavy music", "youtube": "fury songs"}
                ],
                "fear": [
                    {"spotify": "calming music", "youtube": "anxiety relief music"},
                    {"spotify": "peaceful songs", "youtube": "relaxing playlist"},
                    {"spotify": "meditation music", "youtube": "soothing sounds"},
                    {"spotify": "ambient music", "youtube": "calm instrumental"},
                    {"spotify": "zen playlist", "youtube": "stress relief music"}
                ],
                "surprise": [
                    {"spotify": "unexpected hits", "youtube": "surprising music"},
                    {"spotify": "eclectic playlist", "youtube": "unique songs"},
                    {"spotify": "random favorites", "youtube": "diverse music"},
                    {"spotify": "genre mix", "youtube": "unexpected gems"},
                    {"spotify": "discovery playlist", "youtube": "surprising artists"}
                ],
                "disgust": [
                    {"spotify": "cleansing music", "youtube": "purifying sounds"},
                    {"spotify": "fresh playlist", "youtube": "clean vibes"},
                    {"spotify": "renewal songs", "youtube": "refreshing music"},
                    {"spotify": "uplifting tracks", "youtube": "positive energy"},
                    {"spotify": "inspiring music", "youtube": "motivational playlist"}
                ]
            }

            # Get random variation for the detected emotion
            variations = playlist_variations.get(top_emotion.lower(), [
                {"spotify": f"{top_emotion} music", "youtube": f"{top_emotion} playlist"}
            ])
            
            chosen_variation = random.choice(variations)
            
            spotify = f"https://open.spotify.com/search/{chosen_variation['spotify'].replace(' ', '%20')}"
            youtube = f"https://www.youtube.com/results?search_query={chosen_variation['youtube'].replace(' ', '+')}"

            return {"spotify": spotify, "youtube": youtube}

        print("❌ AI keyword generation failed:", response.text)
    except Exception as e:
        print("❌ Error in media keyword generation:", e)

    # Fallback with random generic suggestions
    fallback_variations = [
        {"spotify": "chill music", "youtube": "relaxing playlist"},
        {"spotify": "indie music", "youtube": "alternative songs"},
        {"spotify": "ambient sounds", "youtube": "peaceful music"},
        {"spotify": "lo-fi beats", "youtube": "study music"},
        {"spotify": "acoustic songs", "youtube": "gentle music"}
    ]
    
    chosen_fallback = random.choice(fallback_variations)
    spotify = f"https://open.spotify.com/search/{chosen_fallback['spotify'].replace(' ', '%20')}"
    youtube = f"https://www.youtube.com/results?search_query={chosen_fallback['youtube'].replace(' ', '+')}"
    
    return {"spotify": spotify, "youtube": youtube}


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
