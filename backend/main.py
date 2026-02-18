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

scope = "user-top-read user-read-recently-played"

sp_oauth = SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope=scope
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
    if not code:
        return JSONResponse({"error": "No code received"}, status_code=400)

    token_info = sp_oauth.get_access_token(code, as_dict=True)

    sp = Spotify(auth=token_info["access_token"])

    # Fetch all data immediately
    data = fetch_all_user_data(sp)

    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "data": data,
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
        tracks = sp.current_user_top_tracks(limit=10, time_range=tr)["items"]
        artists = sp.current_user_top_artists(limit=10, time_range=tr)["items"]

        top_tracks[tr] = [
            {
                "name": t["name"],
                "artist": t["artists"][0]["name"],
                "album": t["album"]["name"]
            }
            for t in tracks
        ]

        top_artists[tr] = [
            {
                "name": a["name"],
                "genres": a["genres"]
            }
            for a in artists
        ]

    recently_played = sp.current_user_recently_played(limit=5)["items"]
    recent = [
        {
            "name": item["track"]["name"],
            "artist": item["track"]["artists"][0]["name"]
        }
        for item in recently_played
    ]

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
