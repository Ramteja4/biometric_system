import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import { scanFingerprint } from '../utils/fingerprint';

function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [fingerprintRequired, setFingerprintRequired] = useState(false);
  const [scanningFingerprint, setScanningFingerprint] = useState(false);
  const [fingerprintStatus, setFingerprintStatus] = useState('');
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      const response = await api.post('/api/login', {
        email,
        password
      });

      const { token, requires_fingerprint, user } = response.data;

      if (requires_fingerprint) {
        // First factor passed, now require fingerprint
        setFingerprintRequired(true);
        setLoading(false);
      } else {
        // No fingerprint enrolled, login complete
        login(token, user);
        navigate('/home');
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Login failed. Please try again.');
      setLoading(false);
    }
  };

  const handleFingerprintScan = async () => {
    setScanningFingerprint(true);
    setFingerprintStatus('Scanning fingerprint...');
    setError('');

    try {
      // Capture fingerprint
      const fingerprintData = await scanFingerprint();
      
      setFingerprintStatus('Verifying fingerprint...');

      // Verify fingerprint
      const response = await api.post('/api/verify-fingerprint', {
        fingerprint_data: fingerprintData
      });

      if (response.data.authenticated) {
        setFingerprintStatus('Fingerprint verified successfully!');
        
        // Update token and login
        login(response.data.token, response.data.user);
        
        setTimeout(() => {
          navigate('/home');
        }, 1000);
      } else {
        setError('Fingerprint verification failed. Please try again.');
        setFingerprintStatus('');
        setScanningFingerprint(false);
      }
    } catch (err) {
      setError(err.response?.data?.error || 'Fingerprint verification failed.');
      setFingerprintStatus('');
      setScanningFingerprint(false);
    }
  };

  if (fingerprintRequired) {
    return (
      <div style={{ 
        minHeight: '100vh', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center',
        padding: '20px'
      }}>
        <div className="card">
          <h1>Fingerprint Verification</h1>
          <p>Please scan your fingerprint to complete login</p>
          
          {error && <div className="error-message">{error}</div>}
          
          <div className="fingerprint-scanner">
            <div className="fingerprint-icon">👆</div>
            <p>Place your finger on the scanner</p>
            <button
              className="btn btn-primary"
              onClick={handleFingerprintScan}
              disabled={scanningFingerprint}
            >
              {scanningFingerprint ? (
                <>
                  <span className="loading"></span> {fingerprintStatus}
                </>
              ) : (
                'Scan Fingerprint'
              )}
            </button>
            {fingerprintStatus && (
              <div className={`fingerprint-status ${
                fingerprintStatus.includes('success') ? 'success' : 
                fingerprintStatus.includes('Verifying') ? 'processing' : ''
              }`}>
                {fingerprintStatus}
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      padding: '20px'
    }}>
      <div className="card">
        <h1>Login</h1>
        <p>Enter your credentials to access your account</p>
        
        {error && <div className="error-message">{error}</div>}
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
            />
          </div>
          
          <div className="form-group">
            <label>Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              required
            />
          </div>
          
          <button
            type="submit"
            className="btn btn-primary"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="loading"></span> Logging in...
              </>
            ) : (
              'Login'
            )}
          </button>
        </form>
        
        <div className="link">
          Don't have an account? <Link to="/register">Register here</Link>
        </div>
      </div>
    </div>
  );
}

export default Login;
