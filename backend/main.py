import os
import uuid
import time
import requests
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

SCOPE = "user-top-read user-read-recently-played user-read-email user-read-private user-library-read"

sp_oauth = SpotifyOAuth(
    client_id=os.getenv("SPOTIPY_CLIENT_ID"),
    client_secret=os.getenv("SPOTIPY_CLIENT_SECRET"),
    redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI"),
    scope=SCOPE,
    cache_path=None,
    show_dialog=True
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
    sp = Spotify(auth=access_token)
    print("\nACCESS TOKEN:\n")
    print(access_token)

    # TEST: Try to get audio features for a known popular track
    print("\n=== TESTING AUDIO FEATURES ACCESS ===")
    test_track_id = "3n3Ppam7vgaVa1iaRUc9Lp"  # Mr. Brightside by The Killers
    test_url = f"https://api.spotify.com/v1/audio-features/{test_track_id}"
    test_headers = {"Authorization": f"Bearer {access_token}"}
    
    test_response = requests.get(test_url, headers=test_headers)
    print(f"Test track audio features status: {test_response.status_code}")
    print(f"Test response: {test_response.text[:200]}")
    print("=== END TEST ===\n")

    print("\n\n=== STARTING DATA FETCH ===\n")
    try:
        data = fetch_all_user_data(sp, access_token)
    except Exception as e:
        print(f"ERROR in fetch_all_user_data: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse({"error": f"Failed to fetch Spotify data: {str(e)}"}, status_code=500)

    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        "data": data,
        "token_info": token_info,
        "timestamp": time.time()
    }

    print(f"\n=== SESSION CREATED: {session_id} ===\n")

    return RedirectResponse(
        f"http://127.0.0.1:3000/instant-stats?session={session_id}"
    )
    

def fetch_all_user_data(sp, access_token):
    time_ranges = ["short_term", "medium_term", "long_term"]

    top_tracks = {}
    top_artists = {}
    
    # Get user's market/country
    user_profile = sp.current_user()
    user_market = user_profile.get("country", "US")
    print(f"User market: {user_market}")

    for tr in time_ranges:
        tracks = sp.current_user_top_tracks(limit=50, time_range=tr)["items"]
        artists = sp.current_user_top_artists(limit=10, time_range=tr)["items"]

        track_ids = [
            t["id"]
            for t in tracks
            if t.get("id") is not None
            and t.get("type") == "track"
        ]

        print(f"\n=== Time Range: {tr} ===")
        print(f"Number of tracks: {len(tracks)}")

        # Fetch full track details to get popularity
        print("Fetching track details for popularity...")
        track_details = {}
        batch_size = 50
        
        for i in range(0, len(track_ids), batch_size):
            batch = track_ids[i:i+batch_size]
            ids_string = ",".join(batch)
            
            try:
                url = "https://api.spotify.com/v1/tracks"
                headers = {"Authorization": f"Bearer {access_token}"}
                params = {"ids": ids_string, "market": user_market}
                
                response = requests.get(url, headers=headers, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    for track in data.get("tracks", []):
                        if track:
                            track_details[track["id"]] = track.get("popularity", 0)
                    print(f"Got popularity for {len(track_details)} tracks so far")
                else:
                    print(f"Error fetching track details: {response.status_code}")
            except Exception as e:
                print(f"Exception fetching track details: {str(e)}")
                continue

        print(f"Total tracks with popularity: {len(track_details)}")

        # Use direct API call for audio features (keeping your existing code)
        features = []
        # ... (keep your existing audio features code here - don't change it)

        # Match features and popularity by ID
        enriched_tracks = []
        for t in tracks:
            feature = next((f for f in features if f and f.get("id") == t["id"]), None)
            track_id = t["id"]
            
            enriched_tracks.append({
                "id": track_id,
                "name": t["name"],
                "artist": t["artists"][0]["name"],
                "album": t["album"]["name"],
                "popularity": track_details.get(track_id, 0),  # Use fetched popularity
                "audio_features": {
                    "energy": feature["energy"],
                    "valence": feature["valence"],
                    "danceability": feature["danceability"],
                    "tempo": feature["tempo"],
                    "acousticness": feature["acousticness"],
                    "instrumentalness": feature["instrumentalness"]
                } if feature else None
            })

        print(f"Enriched tracks: {len(enriched_tracks)}")
        if enriched_tracks:
            print(f"Sample popularity: {enriched_tracks[0]['name']} = {enriched_tracks[0]['popularity']}")
        
        top_tracks[tr] = enriched_tracks

        top_artists[tr] = [
            {
                "name": a["name"],
                "genres": a.get("genres", [])
            }
            for a in artists
        ]

    # Recently played
    try:
        recently_played = sp.current_user_recently_played(limit=50)["items"]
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
        
        print(f"Valid tracks with features: {len(valid_tracks)} out of {len(tracks)}")
        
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

@app.get("/api/obscurity-score")
def obscurity_score(session: str):
    session_data = sessions.get(session)

    if not session_data:
        return JSONResponse({"error": "invalid session"}, status_code=401)

    # TTL check
    if time.time() - session_data["timestamp"] > TTL:
        del sessions[session]
        return JSONResponse({"error": "session expired"}, status_code=401)

    tracks = session_data["data"]["top_tracks"]["short_term"]
    
    # Calculate average popularity (0-100 scale)
    if not tracks:
        return JSONResponse({"error": "No tracks available"}, status_code=404)
    
    # DEBUG: Print first few tracks
    print("\n=== OBSCURITY SCORE DEBUG ===")
    print(f"Total tracks: {len(tracks)}")
    for i, t in enumerate(tracks[:5]):
        print(f"Track {i+1}: {t['name']} - Popularity: {t.get('popularity', 'MISSING')}")
    
    popularities = [t.get("popularity", 0) for t in tracks]
    print(f"All popularities: {popularities[:10]}...")
    
    avg_popularity = sum(popularities) / len(popularities)
    print(f"Average popularity: {avg_popularity}")
    print("=== END DEBUG ===\n")
    
    # Invert the score - lower popularity = higher obscurity
    obscurity = 100 - avg_popularity
    
    # Determine label based on obscurity score
    if obscurity >= 75:
        label = "Deep Underground"
        description = "You're mining for gems in the darkest corners of Spotify"
    elif obscurity >= 60:
        label = "Certified Hipster"
        description = "You knew about these artists before they were cool"
    elif obscurity >= 40:
        label = "Indie Explorer"
        description = "You balance the underground with some popular picks"
    elif obscurity >= 25:
        label = "Casual Listener"
        description = "You enjoy a healthy mix of popular and lesser-known tracks"
    else:
        label = "Chart Chaser"
        description = "You're vibing with what everyone else is listening to"
    
    return {
        "obscurity_score": round(obscurity, 1),
        "average_popularity": round(avg_popularity, 1),
        "label": label,
        "description": description,
        "top_obscure_tracks": [
            {
                "name": t["name"],
                "artist": t["artist"],
                "popularity": t.get("popularity", 0)
            }
            for t in sorted(tracks, key=lambda x: x.get("popularity", 0))[:5]
        ],
        "top_popular_tracks": [
            {
                "name": t["name"],
                "artist": t["artist"],
                "popularity": t.get("popularity", 0)
            }
            for t in sorted(tracks, key=lambda x: x.get("popularity", 0), reverse=True)[:5]
        ]
    }

@app.get("/api/recommendations")
def get_recommendations(session: str, mood: str):

    session_data = sessions.get(session)

    if not session_data:
        return JSONResponse({"error": "invalid session"}, status_code=401)

    # TTL check
    if time.time() - session_data["timestamp"] > TTL:
        del sessions[session]
        return JSONResponse({"error": "session expired"}, status_code=401)

    access_token = session_data["token_info"]["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    url = "https://api.spotify.com/v1/search"
    params = {
        "q": mood,
        "type": "playlist",
        "limit": 10
    }

    # Construct full URL for debugging
    from urllib.parse import urlencode
    full_url = f"{url}?{urlencode(params)}"

    print("\n=== RECOMMENDATIONS DEBUG ===")
    print("ACCESS TOKEN (first 20 chars):", access_token[:20])
    print("FULL REQUEST URL:", full_url)
    print("HEADERS:", headers)
    print("================================\n")

    response = requests.get(url, headers=headers, params=params)

    print("SPOTIFY STATUS CODE:", response.status_code)
    print("SPOTIFY RESPONSE TEXT:", response.text[:500])
    print("=== END DEBUG ===\n")

    if response.status_code != 200:
        return JSONResponse(
            {
                "spotify_status": response.status_code,
                "spotify_response": response.text
            },
            status_code=response.status_code
        )

    data = response.json()

    playlists = []
    for item in data.get("playlists", {}).get("items", []):
        try:
            playlists.append({
                "name": item.get("name"),
                "url": item.get("external_urls", {}).get("spotify"),
                "image": item.get("images")[0]["url"] if item.get("images") else None
            })
        except Exception as e:
            print("ERROR PROCESSING PLAYLIST:", e)
            continue


    return playlists
