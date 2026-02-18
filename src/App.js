import './App.css';
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Navbar from "./components/Navbar";
import Home from "./components/Home";
import InstantStats from "./components/InstantStats"; // new stats page

function App() {
  return (
    <Router>
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/instant-stats" element={<InstantStats />} />
      </Routes>
    </Router>
  );
}

export default App;
