import { useEffect, useState } from "react";

function InstantStats() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  const params = new URLSearchParams(window.location.search);
  const session = params.get("session");

  useEffect(() => {
    if (!session) {
      setError("Missing session. Please log in again.");
      return;
    }

    fetch(`http://127.0.0.1:8000/api/instant-stats?session=${session}`)
      .then(res => {
        if (!res.ok) throw new Error("Failed to fetch stats");
        return res.json();
      })
      .then(json => setData(json))
      .catch(err => setError(err.message));
  }, [session]);

  if (error) return <p>{error}</p>;
  if (!data) return <p>Loading...</p>;

  const ranges = {
    short_term: "4 Weeks",
    medium_term: "6 Months",
    long_term: "All Time"
  };

  return (
    <div style={{ padding: "20px" }}>
      <h2>Top Tracks</h2>
      <div style={{ display: "flex", gap: "40px" }}>
        {Object.keys(ranges).map(range => (
          <div key={range}>
            <h3>{ranges[range]}</h3>
            <ol>
              {data.top_tracks[range].map((t, i) => (
                <li key={i}>
                  {t.name} — {t.artist}
                </li>
              ))}
            </ol>
          </div>
        ))}
      </div>

      <h2>Top Artists</h2>
      <div style={{ display: "flex", gap: "40px" }}>
        {Object.keys(ranges).map(range => (
          <div key={range}>
            <h3>{ranges[range]}</h3>
            <ol>
              {data.top_artists[range].map((a, i) => (
                <li key={i}>{a.name}</li>
              ))}
            </ol>
          </div>
        ))}
      </div>

      <h2>Recently Played</h2>
      <ol>
        {data.recently_played.map((r, i) => (
          <li key={i}>
            {r.name} — {r.artist}
          </li>
        ))}
      </ol>
    </div>
  );
}

export default InstantStats;
