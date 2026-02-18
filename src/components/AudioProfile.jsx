import { useEffect, useState } from "react";
import { useSession } from "../SessionContext";
import {
  Radar, RadarChart, PolarGrid,
  PolarAngleAxis, PolarRadiusAxis,
  Legend, ResponsiveContainer
} from "recharts";

function AudioProfile() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  
  const { session } = useSession();

  useEffect(() => {
    if (!session) {
      setError("No session found. Please log in with Spotify first.");
      return;
    }

    fetch(`http://127.0.0.1:8000/api/audio-profile?session=${session}`)
      .then(res => res.json())
      .then(json => {
        console.log("Received data:", json);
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
        <p>Loading audio profile...</p>
      </div>
    );
  }

  const chartData = [
    { feature: "Energy", short: data.short_term.energy, long: data.long_term.energy },
    { feature: "Valence", short: data.short_term.valence, long: data.long_term.valence },
    { feature: "Danceability", short: data.short_term.danceability, long: data.long_term.danceability },
    { feature: "Acousticness", short: data.short_term.acousticness, long: data.long_term.acousticness },
    { feature: "Instrumentalness", short: data.short_term.instrumentalness, long: data.long_term.instrumentalness },
  ];

  return (
    <div style={{ padding: "40px" }}>
      <h2>Your Audio Profile</h2>
      <p>Comparing your recent listening (4 weeks) vs all-time favorites</p>

      <ResponsiveContainer width="100%" height={500}>
        <RadarChart data={chartData}>
          <PolarGrid />
          <PolarAngleAxis dataKey="feature" />
          <PolarRadiusAxis domain={[0, 1]} />
          <Radar
            name="Recent (4 weeks)"
            dataKey="short"
            stroke="#1DB954"
            fill="#1DB954"
            fillOpacity={0.5}
          />
          <Radar
            name="All Time"
            dataKey="long"
            stroke="#8884d8"
            fill="#8884d8"
            fillOpacity={0.3}
          />
          <Legend />
        </RadarChart>
      </ResponsiveContainer>

      <div style={{ marginTop: "40px" }}>
        <h3>What this means:</h3>
        <ul>
          <li><strong>Energy:</strong> High = intense/fast, Low = calm/slow</li>
          <li><strong>Valence:</strong> High = happy/cheerful, Low = sad/angry</li>
          <li><strong>Danceability:</strong> How suitable for dancing</li>
          <li><strong>Acousticness:</strong> Use of acoustic instruments</li>
          <li><strong>Instrumentalness:</strong> Likelihood of no vocals</li>
        </ul>
      </div>
    </div>
  );
}

export default AudioProfile;