import './App.css';
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { SessionProvider } from "./SessionContext";
import Navbar from "./components/Navbar";
import Home from "./components/Home";
import InstantStats from "./components/InstantStats";
import AudioProfile from "./components/AudioProfile";
import ObscurityScore from "./components/ObscurityScore";
import MyRecommendations from "./components/MyRecommendations";

function App() {
  return (
    <SessionProvider>
      <Router>
        <Navbar />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/instant-stats" element={<InstantStats />} />
          <Route path="/audio-profile" element={<AudioProfile />} />
          <Route path="/obscurity-score" element={<ObscurityScore />} />
          <Route path="/recommendations" element={<MyRecommendations />} />
        </Routes>
      </Router>
    </SessionProvider>
  );
}

export default App;