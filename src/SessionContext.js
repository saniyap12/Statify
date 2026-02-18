import { createContext, useContext, useState, useEffect } from 'react';

const SessionContext = createContext();

export function SessionProvider({ children }) {
  const [session, setSession] = useState(null);

  // Persist session in localStorage
  useEffect(() => {
    const saved = localStorage.getItem('spotify_session');
    if (saved) {
      setSession(saved);
    }
  }, []);

  const saveSession = (newSession) => {
    setSession(newSession);
    if (newSession) {
      localStorage.setItem('spotify_session', newSession);
    } else {
      localStorage.removeItem('spotify_session');
    }
  };

  return (
    <SessionContext.Provider value={{ session, setSession: saveSession }}>
      {children}
    </SessionContext.Provider>
  );
}

export function useSession() {
  const context = useContext(SessionContext);
  if (!context) {
    throw new Error('useSession must be used within SessionProvider');
  }
  return context;
}