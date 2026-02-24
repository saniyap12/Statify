import { useState, useEffect } from "react";
import { useSession } from "../SessionContext";

function MyRecommendations() {
  const [mood, setMood] = useState("");
  const [playlists, setPlaylists] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const moods = ["happy", "sad", "chill", "focus", "hype"];
  const { session } = useSession();

  useEffect(() => {
    if (!session) {
      setError("No session found. Please log in with Spotify first.");
    }
  }, [session]);

  const fetchRecommendations = async (selectedMood) => {
    if (!session) {
      setError("No session found.");
      return;
    }

    setMood(selectedMood);
    setLoading(true);
    setError("");
    setPlaylists([]);

    try {
      const res = await fetch(
        `http://127.0.0.1:8000/api/recommendations?session=${session}&mood=${selectedMood}`
      );

      const data = await res.json();

      if (!res.ok) {
        setError(data.spotify_response || "Failed to fetch recommendations.");
      } else {
        setPlaylists(data);
      }
    } catch (err) {
      console.error("Error fetching recommendations:", err);
      setError("Network error.");
    }

    setLoading(false);
  };

  return (
    <div style={{ padding: "40px" }}>
      <h2>My Recommendations</h2>

      {error && (
        <p style={{ color: "red", marginBottom: "20px" }}>{error}</p>
      )}

      <div style={{ marginBottom: "20px" }}>
        {moods.map((m) => (
          <button
            key={m}
            onClick={() => fetchRecommendations(m)}
            style={{
              marginRight: "10px",
              padding: "10px 15px",
              cursor: "pointer",
              backgroundColor: mood === m ? "#1DB954" : "#eee",
              border: "none",
              borderRadius: "6px"
            }}
          >
            {m.charAt(0).toUpperCase() + m.slice(1)}
          </button>
        ))}
      </div>

      {loading && <p>Loading recommendations...</p>}

      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fill, 180px)",
          gap: "20px"
        }}
      >
        {playlists.map((playlist, index) => (
          <div key={index} style={{ textAlign: "center" }}>
            {playlist.image && (
              <img
                src={playlist.image}
                alt={playlist.name}
                style={{ width: "150px", borderRadius: "8px" }}
              />
            )}
            <p style={{ fontWeight: "bold" }}>{playlist.name}</p>
            <a
              href={playlist.url}
              target="_blank"
              rel="noopener noreferrer"
              style={{
                display: "block",
                marginTop: "5px",
                color: "#1DB954"
              }}
            >
              Open in Spotify
            </a>
          </div>
        ))}
      </div>
    </div>
  );
}

export default MyRecommendations;
