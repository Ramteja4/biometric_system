import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import Navbar from '../components/Navbar';

function Home() {
  const { user, isAuthenticated } = useAuth();
  const navigate = useNavigate();
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login');
      return;
    }

    // Fetch dashboard data
    api.get('/api/home')
      .then(response => {
        setDashboardData(response.data);
      })
      .catch(error => {
        console.error('Failed to fetch dashboard data:', error);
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

  return (
    <div>
      <Navbar />
      <div className="dashboard">
        <div className="dashboard-card">
          <h2>Welcome to Secure Dashboard</h2>
          <p>
            You have successfully authenticated using multi-factor authentication
            (email/password + fingerprint verification).
          </p>
          {dashboardData && (
            <div style={{ marginTop: '20px' }}>
              <p><strong>Email:</strong> {dashboardData.user?.email}</p>
              <p><strong>Fingerprint Enrolled:</strong> {
                dashboardData.user?.fingerprint_enrolled ? 'Yes' : 'No'
              }</p>
            </div>
          )}
        </div>
        
        <div className="dashboard-card">
          <h2>Security Features</h2>
          <ul style={{ lineHeight: '2', color: '#666' }}>
            <li>✓ Multi-factor authentication (MFA)</li>
            <li>✓ Encrypted biometric template storage</li>
            <li>✓ JWT-based session management</li>
            <li>✓ Secure cloud database</li>
            <li>✓ No raw fingerprint images stored</li>
          </ul>
        </div>
        
        <div className="dashboard-card">
          <h2>System Information</h2>
          <p style={{ color: '#666' }}>
            This system uses advanced encryption (AES-256) to protect your biometric
            data. Your fingerprint template is encrypted before storage and never
            stored as a raw image. All authentication is performed using secure
            cryptographic operations.
          </p>
        </div>
      </div>
    </div>
  );
}

export default Home;
