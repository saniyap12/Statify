import React from 'react';
import './style.css';

function Home() {
    const backend = "http://localhost:8000"; // backend URL

    const loginWithSpotify = () => {
        // Redirects browser to backend login route
        window.location.href = `${backend}/login`;
    };

    return (
        <div className='container'>
            <section className="site-title">
                <div className="site-background">
                    <h1>Want to know which songs you listen to the most?</h1>
                    <h2>The countries that love your favourite artist?</h2>
                    <h2>Statistics, patterns, data all come together for some great insights</h2>
                    <br />
                    <h2>Login to your Spotify account here to find out</h2>
                    <button onClick={loginWithSpotify}>Login with Spotify</button>
                </div>
            </section>
            <div className="homepage2">
                <h1>
                    We listen to tons of songs every day <br />
                    Different genres, different artists
                </h1>
            </div>
        </div>
    );
}

export default Home;
