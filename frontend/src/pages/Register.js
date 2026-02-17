import React, { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import { scanFingerprint } from '../utils/fingerprint';

function Register() {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    first_name: '',
    last_name: '',
    phone: ''
  });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(false);
  const [scanningFingerprint, setScanningFingerprint] = useState(false);
  const [fingerprintCaptured, setFingerprintCaptured] = useState(false);
  const [fingerprintData, setFingerprintData] = useState(null);
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleFingerprintCapture = async () => {
    setScanningFingerprint(true);
    setError('');

    try {
      const data = await scanFingerprint();
      setFingerprintData(data);
      setFingerprintCaptured(true);
      setSuccess('Fingerprint captured successfully!');
    } catch (err) {
      setError('Failed to capture fingerprint. Please try again.');
    } finally {
      setScanningFingerprint(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    // Validation
    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (formData.password.length < 8) {
      setError('Password must be at least 8 characters long');
      return;
    }

    setLoading(true);

    try {
      const response = await api.post('/api/register', {
        email: formData.email,
        password: formData.password,
        fingerprint_data: fingerprintData,
        profile: {
          first_name: formData.first_name,
          last_name: formData.last_name,
          phone: formData.phone
        }
      });

      const { token, user } = response.data;
      
      login(token, user);
      setSuccess('Registration successful! Redirecting...');
      
      setTimeout(() => {
        navigate('/home');
      }, 1500);
    } catch (err) {
      setError(err.response?.data?.error || 'Registration failed. Please try again.');
      setLoading(false);
    }
  };

  return (
    <div style={{ 
      minHeight: '100vh', 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'center',
      padding: '20px'
    }}>
      <div className="card">
        <h1>Register</h1>
        <p>Create your account with email, password, and fingerprint</p>
        
        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>First Name</label>
            <input
              type="text"
              name="first_name"
              value={formData.first_name}
              onChange={handleChange}
              placeholder="Enter your first name"
              required
            />
          </div>
          
          <div className="form-group">
            <label>Last Name</label>
            <input
              type="text"
              name="last_name"
              value={formData.last_name}
              onChange={handleChange}
              placeholder="Enter your last name"
              required
            />
          </div>
          
          <div className="form-group">
            <label>Email</label>
            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="Enter your email"
              required
            />
          </div>
          
          <div className="form-group">
            <label>Phone</label>
            <input
              type="tel"
              name="phone"
              value={formData.phone}
              onChange={handleChange}
              placeholder="Enter your phone number"
            />
          </div>
          
          <div className="form-group">
            <label>Password</label>
            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter your password (min 8 characters)"
              required
            />
          </div>
          
          <div className="form-group">
            <label>Confirm Password</label>
            <input
              type="password"
              name="confirmPassword"
              value={formData.confirmPassword}
              onChange={handleChange}
              placeholder="Confirm your password"
              required
            />
          </div>
          
          <div className="fingerprint-scanner">
            <div className="fingerprint-icon">👆</div>
            <p>Capture your fingerprint for secure authentication</p>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={handleFingerprintCapture}
              disabled={scanningFingerprint || fingerprintCaptured}
            >
              {scanningFingerprint ? (
                <>
                  <span className="loading"></span> Scanning...
                </>
              ) : fingerprintCaptured ? (
                '✓ Fingerprint Captured'
              ) : (
                'Capture Fingerprint'
              )}
            </button>
            {fingerprintCaptured && (
              <div className="fingerprint-status success">
                Fingerprint ready for registration
              </div>
            )}
          </div>
          
          <button
            type="submit"
            className="btn btn-primary"
            disabled={loading || !fingerprintCaptured}
          >
            {loading ? (
              <>
                <span className="loading"></span> Registering...
              </>
            ) : (
              'Register'
            )}
          </button>
        </form>
        
        <div className="link">
          Already have an account? <Link to="/login">Login here</Link>
        </div>
      </div>
    </div>
  );
}

export default Register;
