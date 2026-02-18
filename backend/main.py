import os
import uuid
import time
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SCOPE = "user-top-read user-read-recently-played user-read-email user-read-private"

sp_oauth = SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope=SCOPE,
    cache_path=None,
    show_dialog=True  # Force re-auth to ensure new scope is applied
)

# In-memory cache with TTL
sessions = {}
TTL = 1800  # 30 minutes


@app.get("/login")
def login():
    auth_url = sp_oauth.get_authorize_url()
    return RedirectResponse(auth_url)


@app.get("/callback")
def callback(request: Request):
    code = request.query_params.get("code")
    error = request.query_params.get("error")
    
    if error:
        return JSONResponse({"error": f"Spotify auth error: {error}"}, status_code=400)
    
    if not code:
        return JSONResponse({"error": "No code received"}, status_code=400)

    try:
        token_info = sp_oauth.get_access_token(code, as_dict=True, check_cache=False)
    except Exception as e:
        return JSONResponse({"error": f"Token exchange failed: {str(e)}"}, status_code=500)

    access_token = token_info["access_token"]

    # Use direct token (NOT auth_manager)
    sp = Spotify(auth=access_token)

    try:
        data = fetch_all_user_data(sp)
    except Exception as e:
        return JSONResponse({"error": f"Failed to fetch Spotify data: {str(e)}"}, status_code=500)

    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "data": data,
        "token_info": token_info,  # Store for potential token refresh later
        "timestamp": time.time()
    }

    return RedirectResponse(
        f"http://127.0.0.1:3000/instant-stats?session={session_id}"
    )
    

def fetch_all_user_data(sp):
    time_ranges = ["short_term", "medium_term", "long_term"]

    top_tracks = {}
    top_artists = {}

    for tr in time_ranges:
        tracks = sp.current_user_top_tracks(limit=50, time_range=tr)["items"]
        artists = sp.current_user_top_artists(limit=10, time_range=tr)["items"]

        track_ids = [
            t["id"]
            for t in tracks
            if t.get("id") is not None
            and t.get("type") == "track"
        ]

        # Batch audio features call with error handling
        features = []
        for i in range(0, len(track_ids), 100):
            batch = track_ids[i:i+100]
            try:
                batch_features = sp.audio_features(batch)
                # Filter out None values
                features.extend([f for f in batch_features if f is not None])
            except Exception as e:
                print(f"Error fetching audio features for batch {i}: {str(e)}")
                # Continue without features for this batch
                continue

        # Match features by ID instead of position
        enriched_tracks = []
        for t in tracks:
            # Find matching feature by ID
            feature = next((f for f in features if f and f.get("id") == t["id"]), None)
            
            if not feature:
                # Track without features - include basic info only
                enriched_tracks.append({
                    "id": t["id"],
                    "name": t["name"],
                    "artist": t["artists"][0]["name"],
                    "album": t["album"]["name"],
                    "popularity": t.get("popularity", 0),
                    "audio_features": None  # Mark as missing
                })
                continue

            enriched_tracks.append({
                "id": t["id"],
                "name": t["name"],
                "artist": t["artists"][0]["name"],
                "album": t["album"]["name"],
                "popularity": t.get("popularity", 0),
                "audio_features": {
                    "energy": feature["energy"],
                    "valence": feature["valence"],
                    "danceability": feature["danceability"],
                    "tempo": feature["tempo"],
                    "acousticness": feature["acousticness"],
                    "instrumentalness": feature["instrumentalness"]
                }
            })

        top_tracks[tr] = enriched_tracks

        top_artists[tr] = [
            {
                "name": a["name"],
                "genres": a["genres"]
            }
            for a in artists
        ]

    # Recently played
    try:
        recently_played = sp.current_user_recently_played(limit=10)["items"]
        recent = [
            {
                "name": item["track"]["name"],
                "artist": item["track"]["artists"][0]["name"],
                "played_at": item["played_at"]
            }
            for item in recently_played
        ]
    except Exception as e:
        print(f"Error fetching recently played: {str(e)}")
        recent = []

    return {
        "top_tracks": top_tracks,
        "top_artists": top_artists,
        "recently_played": recent
    }


@app.get("/api/instant-stats")
def instant_stats(session: str):
    session_data = sessions.get(session)

    if not session_data:
        return JSONResponse({"error": "invalid session"}, status_code=401)

    # TTL check
    if time.time() - session_data["timestamp"] > TTL:
        del sessions[session]
        return JSONResponse({"error": "session expired"}, status_code=401)

    return session_data["data"]

@app.get("/api/audio-profile")
def audio_profile(session: str):
    session_data = sessions.get(session)

    if not session_data:
        return JSONResponse({"error": "invalid session"}, status_code=401)

    # TTL check
    if time.time() - session_data["timestamp"] > TTL:
        del sessions[session]
        return JSONResponse({"error": "session expired"}, status_code=401)

    data = session_data["data"]["top_tracks"]

    def aggregate(tracks):
        # Filter tracks that have audio features
        valid_tracks = [
            t for t in tracks 
            if t.get("audio_features") is not None
        ]
        
        print(f"Valid tracks with features: {len(valid_tracks)} out of {len(tracks)}")  # DEBUG
        
        if not valid_tracks:
            return None
            
        keys = ["energy", "valence", "danceability", "acousticness", "instrumentalness"]
        agg = {k: 0.0 for k in keys}

        for t in valid_tracks:
            for k in keys:
                agg[k] += t["audio_features"][k]

        count = len(valid_tracks)
        return {k: round(agg[k] / count, 3) for k in keys}

    short_profile = aggregate(data.get("short_term", []))
    long_profile = aggregate(data.get("long_term", []))

    if not short_profile or not long_profile:
        # Return dummy data so the chart still renders
        print("WARNING: No valid audio features, returning default profile")
        return {
            "short_term": {
                "energy": 0.5,
                "valence": 0.5,
                "danceability": 0.5,
                "acousticness": 0.5,
                "instrumentalness": 0.5
            },
            "long_term": {
                "energy": 0.5,
                "valence": 0.5,
                "danceability": 0.5,
                "acousticness": 0.5,
                "instrumentalness": 0.5
            },
            "warning": "Audio features not available - showing default values"
        }

    return {
        "short_term": short_profile,
        "long_term": long_profile
    }