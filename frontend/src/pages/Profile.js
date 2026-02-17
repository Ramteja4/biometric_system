import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import Navbar from '../components/Navbar';

function Profile() {
  const { isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    // Fetch profile data
    api.get('/api/profile')
      .then(response => {
        setProfile(response.data);
      })
      .catch(error => {
        setError('Failed to load profile');
        console.error('Profile fetch error:', error);
      })
      .finally(() => {
        setLoading(false);
      });
  }, [isAuthenticated, navigate]);

  if (loading) {
    return (
      <div style={{ 
        minHeight: '100vh', 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'center' 
      }}>
        <div className="loading"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div>
        <Navbar />
        <div className="dashboard">
          <div className="dashboard-card">
            <div className="error-message">{error}</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      <Navbar />
      <div className="dashboard">
        <div className="dashboard-card">
          <h2>User Profile</h2>
          {profile && (
            <div className="profile-info">
              <div className="profile-item">
                <label>Email</label>
                <value>{profile.email}</value>
              </div>
              
              {profile.profile && (
                <>
                  <div className="profile-item">
                    <label>First Name</label>
                    <value>{profile.profile.first_name || 'Not provided'}</value>
                  </div>
                  
                  <div className="profile-item">
                    <label>Last Name</label>
                    <value>{profile.profile.last_name || 'Not provided'}</value>
                  </div>
                  
                  <div className="profile-item">
                    <label>Phone</label>
                    <value>{profile.profile.phone || 'Not provided'}</value>
                  </div>
                </>
              )}
              
              <div className="profile-item">
                <label>Fingerprint Status</label>
                <value>{profile.fingerprint_enrolled ? 'Enrolled' : 'Not Enrolled'}</value>
              </div>
              
              <div className="profile-item">
                <label>Account Created</label>
                <value>
                  {profile.created_at 
                    ? new Date(profile.created_at).toLocaleDateString()
                    : 'Unknown'
                  }
                </value>
              </div>
              
              {profile.last_login && (
                <div className="profile-item">
                  <label>Last Login</label>
                  <value>
                    {new Date(profile.last_login).toLocaleString()}
                  </value>
                </div>
              )}
            </div>
          )}
        </div>
        
        <div className="dashboard-card">
          <h2>Privacy Notice</h2>
          <p style={{ color: '#666', lineHeight: '1.8' }}>
            Your biometric data is stored securely using AES-256 encryption.
            No raw fingerprint images are stored in the system. Only encrypted
            templates are saved in the cloud database. Your fingerprint data
            cannot be reconstructed from the stored template.
          </p>
        </div>
      </div>
    </div>
  );
}

export default Profile;
