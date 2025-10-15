import { useState, useEffect } from 'react';import { useState } from 'react';import { useState } from 'react'

import { LogOut } from 'lucide-react';

import Login from './components/Login';import FileUpload from './components/FileUpload';import reactLogo from './assets/react.svg'

import FileUpload from './components/FileUpload';

import FileList from './components/FileList';import FileList from './components/FileList';import viteLogo from '/vite.svg'

import SystemMonitor from './components/SystemMonitor';

import { onAuthChange, signOut } from './services/auth';import SystemMonitor from './components/SystemMonitor';import './App.css'

import './App.css';

import './App.css';

function App() {

  const [user, setUser] = useState(null);function App() {

  const [loading, setLoading] = useState(true);

  const [refreshTrigger, setRefreshTrigger] = useState(0);function App() {  const [count, setCount] = useState(0)



  useEffect(() => {  const [refreshTrigger, setRefreshTrigger] = useState(0);

    // Listen for auth state changes

    const unsubscribe = onAuthChange(async (firebaseUser) => {  return (

      if (firebaseUser) {

        // Update token in localStorage  const handleUploadComplete = () => {    <>

        const token = await firebaseUser.getIdToken();

        localStorage.setItem('auth_token', token);    setRefreshTrigger(prev => prev + 1);      <div>

        setUser(firebaseUser);

      } else {  };        <a href="https://vite.dev" target="_blank">

        localStorage.removeItem('auth_token');

        setUser(null);          <img src={viteLogo} className="logo" alt="Vite logo" />

      }

      setLoading(false);  return (        </a>

    });

    <div className="app">        <a href="https://react.dev" target="_blank">

    return () => unsubscribe();

  }, []);      <header className="header">          <img src={reactLogo} className="logo react" alt="React logo" />



  const handleLoginSuccess = (firebaseUser) => {        <h1>NovaDrive</h1>        </a>

    setUser(firebaseUser);

  };        <p>Distributed File Storage</p>      </div>



  const handleLogout = async () => {      </header>      <h1>Vite + React</h1>

    try {

      await signOut();      <div className="card">

      setUser(null);

    } catch (error) {      <main className="main">        <button onClick={() => setCount((count) => count + 1)}>

      console.error('Logout failed:', error);

    }        <div className="grid">          count is {count}

  };

          <div className="col-left">        </button>

  const handleUploadComplete = () => {

    setRefreshTrigger(prev => prev + 1);            <FileUpload onUploadComplete={handleUploadComplete} />        <p>

  };

            <FileList refreshTrigger={refreshTrigger} />          Edit <code>src/App.jsx</code> and save to test HMR

  if (loading) {

    return (          </div>        </p>

      <div className="app">

        <div style={{                 </div>

          display: 'flex', 

          alignItems: 'center',           <div className="col-right">      <p className="read-the-docs">

          justifyContent: 'center', 

          minHeight: '100vh',            <SystemMonitor />        Click on the Vite and React logos to learn more

          color: 'white',

          fontSize: '1.2rem'          </div>      </p>

        }}>

          Loading...        </div>    </>

        </div>

      </div>      </main>  )

    );

  }    </div>}



  if (!user) {  );

    return <Login onLoginSuccess={handleLoginSuccess} />;

  }}export default App



  return (

    <div className="app">export default App;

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
