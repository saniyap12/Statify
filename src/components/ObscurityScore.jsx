import { useEffect, useState } from "react";
import { useSession } from "../SessionContext";

function ObscurityScore() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  
  const { session } = useSession();

  useEffect(() => {
    if (!session) {
      setError("No session found. Please log in with Spotify first.");
      return;
    }

    fetch(`http://127.0.0.1:8000/api/obscurity-score?session=${session}`)
      .then(res => res.json())
      .then(json => {
        if (json.error) {
          setError(json.error);
        } else {
          setData(json);
        }
      })
      .catch(err => {
        console.error("Fetch error:", err);
        setError(err.message);
      });
  }, [session]);

  if (error) {
    return (
      <div style={{ padding: "40px" }}>
        <h2>Error</h2>
        <p>{error}</p>
      </div>
    );
  }

  if (!data) {
    return (
      <div style={{ padding: "40px" }}>
        <p>Loading obscurity score...</p>
      </div>
    );
  }

  return (
    <div style={{ padding: "40px", maxWidth: "800px", margin: "0 auto" }}>
      <h1>Your Obscurity Score</h1>
      
      {/* Big score display */}
      <div style={{
        textAlign: "center",
        padding: "40px",
        background: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
        borderRadius: "20px",
        color: "white",
        marginBottom: "30px"
      }}>
        <div style={{ fontSize: "72px", fontWeight: "bold", marginBottom: "10px" }}>
          {data.obscurity_score}
        </div>
        <div style={{ fontSize: "28px", fontWeight: "600", marginBottom: "10px" }}>
          {data.label}
        </div>
        <div style={{ fontSize: "16px", opacity: 0.9 }}>
          {data.description}
        </div>
      </div>

      {/* Explanation */}
      <div style={{ marginBottom: "40px", fontSize: "14px", color: "#666" }}>
        <p>
          Your obscurity score is based on the average popularity of your top tracks. 
          Spotify's popularity metric ranges from 0-100, where 100 is the most popular. 
          Your average track popularity is <strong>{data.average_popularity}</strong>.
        </p>
      </div>

      {/* Two columns */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "30px" }}>
        {/* Most obscure */}
        <div>
          <h3 style={{ marginBottom: "15px" }}>Your Most Obscure Tracks</h3>
          <ol style={{ paddingLeft: "20px" }}>
            {data.top_obscure_tracks.map((track, i) => (
              <li key={i} style={{ marginBottom: "10px" }}>
                <div style={{ fontWeight: "500" }}>{track.name}</div>
                <div style={{ fontSize: "14px", color: "#666" }}>
                  {track.artist} • Popularity: {track.popularity}
                </div>
              </li>
            ))}
          </ol>
        </div>

        {/* Most popular */}
        <div>
          <h3 style={{ marginBottom: "15px" }}>Your Most Popular Tracks</h3>
          <ol style={{ paddingLeft: "20px" }}>
            {data.top_popular_tracks.map((track, i) => (
              <li key={i} style={{ marginBottom: "10px" }}>
                <div style={{ fontWeight: "500" }}>{track.name}</div>
                <div style={{ fontSize: "14px", color: "#666" }}>
                  {track.artist} • Popularity: {track.popularity}
                </div>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </div>
  );
}

export default ObscurityScore;