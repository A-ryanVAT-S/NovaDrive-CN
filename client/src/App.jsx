import { useState, useEffect } from 'react';
import { LogOut } from 'lucide-react';

import Login from './components/Login';
import FileUpload from './components/FileUpload';
import FileList from './components/FileList';
import SystemMonitor from './components/SystemMonitor';
import { onAuthChange, signOut } from './services/auth';

import './App.css';

function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  useEffect(() => {
    // Listen for auth state changes
    const unsubscribe = onAuthChange(async (firebaseUser) => {
      if (firebaseUser) {
        // Update token in localStorage
        const token = await firebaseUser.getIdToken();
        localStorage.setItem('auth_token', token);
        setUser(firebaseUser);
      } else {
        localStorage.removeItem('auth_token');
        setUser(null);
      }
      setLoading(false);
    });

    return () => unsubscribe();
  }, []);

  const handleLoginSuccess = (firebaseUser) => {
    setUser(firebaseUser);
  };

  const handleLogout = async () => {
    try {
      await signOut();
      setUser(null);
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const handleUploadComplete = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  if (loading) {
    return (
      <div className="app">
        <div style={{
          display: 'flex', 
          alignItems: 'center',
          justifyContent: 'center', 
          minHeight: '100vh',
          color: 'white',
          fontSize: '1.2rem'
        }}>
          Loading...
        </div>
      </div>
    );
  }

  if (!user) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="app">
      <header className="header">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', maxWidth: '1400px', margin: '0 auto' }}>
          <div>
            <h1>NovaDrive</h1>
            <p>Distributed File Storage</p>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <span style={{ color: '#666', fontSize: '0.9rem' }}>
              {user.email || user.phoneNumber || 'User'}
            </span>
            <button 
              onClick={handleLogout} 
              className="btn btn-icon"
              title="Logout"
              style={{ background: '#fee', color: '#c00' }}
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </header>

      <main className="main">
        <div className="grid">
          <div className="col-left">
            <FileUpload onUploadComplete={handleUploadComplete} />
            <FileList refreshTrigger={refreshTrigger} />
          </div>
          
          <div className="col-right">
            <SystemMonitor />
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
