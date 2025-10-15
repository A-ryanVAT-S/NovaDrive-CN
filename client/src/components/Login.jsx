import { useState } from 'react';
import { Mail, Phone, Chrome } from 'lucide-react';
import { signInWithEmail, signUpWithEmail, signInWithGoogle, sendOTP, verifyOTP } from '../services/auth';
import { login as apiLogin } from '../api/client';

function Login({ onLoginSuccess }) {
  const [mode, setMode] = useState('email'); // email, phone, signup
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [phone, setPhone] = useState('');
  const [otp, setOtp] = useState('');
  const [confirmationResult, setConfirmationResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleEmailLogin = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const user = await signInWithEmail(email, password);
      const token = await user.getIdToken();
      
      // Send token to coordinator
      await apiLogin(token);
      localStorage.setItem('auth_token', token);
      
      onLoginSuccess(user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleEmailSignup = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const user = await signUpWithEmail(email, password);
      const token = await user.getIdToken();
      
      await apiLogin(token);
      localStorage.setItem('auth_token', token);
      
      onLoginSuccess(user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleGoogleLogin = async () => {
    setLoading(true);
    setError('');

    try {
      const user = await signInWithGoogle();
      const token = await user.getIdToken();
      
      await apiLogin(token);
      localStorage.setItem('auth_token', token);
      
      onLoginSuccess(user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handlePhoneSendOTP = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const result = await sendOTP(phone);
      setConfirmationResult(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handlePhoneVerifyOTP = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const user = await verifyOTP(confirmationResult, otp);
      const token = await user.getIdToken();
      
      await apiLogin(token);
      localStorage.setItem('auth_token', token);
      
      onLoginSuccess(user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <div className="login-header">
          <h1>NovaDrive</h1>
          <p>Secure Distributed Storage</p>
        </div>

        {error && <div className="error-message">{error}</div>}

        <div className="auth-tabs">
          <button
            className={`tab ${mode === 'email' ? 'active' : ''}`}
            onClick={() => setMode('email')}
          >
            <Mail size={18} />
            Email
          </button>
          <button
            className={`tab ${mode === 'phone' ? 'active' : ''}`}
            onClick={() => setMode('phone')}
          >
            <Phone size={18} />
            Phone
          </button>
        </div>

        {mode === 'email' && (
          <form onSubmit={mode === 'signup' ? handleEmailSignup : handleEmailLogin} className="auth-form">
            <div className="form-group">
              <label>Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@example.com"
                required
              />
            </div>

            <div className="form-group">
              <label>Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter password"
                required
                minLength={6}
              />
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Please wait...' : mode === 'signup' ? 'Sign Up' : 'Sign In'}
            </button>

            <div className="auth-switch">
              {mode === 'signup' ? (
                <>
                  Already have an account?{' '}
                  <button type="button" onClick={() => setMode('email')} className="link-btn">
                    Sign In
                  </button>
                </>
              ) : (
                <>
                  Don't have an account?{' '}
                  <button type="button" onClick={() => setMode('signup')} className="link-btn">
                    Sign Up
                  </button>
                </>
              )}
            </div>
          </form>
        )}

        {mode === 'phone' && (
          <div className="auth-form">
            {!confirmationResult ? (
              <form onSubmit={handlePhoneSendOTP}>
                <div className="form-group">
                  <label>Phone Number</label>
                  <input
                    type="tel"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="+1234567890"
                    required
                  />
                  <small>Include country code (e.g., +1 for US)</small>
                </div>

                <button type="submit" className="btn btn-primary" disabled={loading}>
                  {loading ? 'Sending...' : 'Send OTP'}
                </button>
              </form>
            ) : (
              <form onSubmit={handlePhoneVerifyOTP}>
                <div className="form-group">
                  <label>Enter OTP</label>
                  <input
                    type="text"
                    value={otp}
                    onChange={(e) => setOtp(e.target.value)}
                    placeholder="123456"
                    required
                    maxLength={6}
                  />
                  <small>Check your phone for the verification code</small>
                </div>

                <button type="submit" className="btn btn-primary" disabled={loading}>
                  {loading ? 'Verifying...' : 'Verify OTP'}
                </button>

                <button
                  type="button"
                  onClick={() => setConfirmationResult(null)}
                  className="link-btn"
                  style={{ marginTop: '1rem', display: 'block', textAlign: 'center' }}
                >
                  Use different number
                </button>
              </form>
            )}
          </div>
        )}

        <div className="divider">
          <span>or</span>
        </div>

        <button onClick={handleGoogleLogin} className="btn btn-google" disabled={loading}>
          <Chrome size={20} />
          Continue with Google
        </button>

        <div id="recaptcha-container"></div>
      </div>
    </div>
  );
}

export default Login;
