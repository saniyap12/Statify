import { useState } from "react";

function MyRecommendations() {
  const [mood, setMood] = useState("");
  const [tracks, setTracks] = useState([]);
  const [loading, setLoading] = useState(false);

  const moods = ["happy", "sad", "chill", "focus", "hype"];

  const fetchRecommendations = async (selectedMood) => {
    setMood(selectedMood);
    setLoading(true);
    setTracks([]);

    try {
      const res = await fetch(
        `http://127.0.0.1:8000/api/recommendations?mood=${selectedMood}`
      );
      const data = await res.json();

      if (data.tracks) {
        setTracks(data.tracks);
      }
    } catch (err) {
      console.error("Error fetching recommendations:", err);
    }

    setLoading(false);
  };

  return (
    <div style={{ padding: "40px" }}>
      <h2>My Recommendations</h2>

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

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, 180px)", gap: "20px" }}>
        {tracks.map((track) => (
          <div key={track.id} style={{ textAlign: "center" }}>
            {track.album_image && (
              <img
                src={track.album_image}
                alt={track.name}
                style={{ width: "150px", borderRadius: "8px" }}
              />
            )}
            <p style={{ fontWeight: "bold" }}>{track.name}</p>
            <p style={{ fontSize: "14px", color: "#555" }}>{track.artist}</p>
            {track.preview_url && (
              <audio controls src={track.preview_url} style={{ width: "100%" }} />
            )}
            <a
              href={track.external_url}
              target="_blank"
              rel="noopener noreferrer"
              style={{ display: "block", marginTop: "5px", color: "#1DB954" }}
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
