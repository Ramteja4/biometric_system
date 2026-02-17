import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

function Navbar() {
  const { logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="navbar-content">
        <Link to="/home" className="navbar-brand">
          🔐 Biometric Auth
        </Link>
        <div className="navbar-links">
          <Link to="/home">Home</Link>
          <Link to="/profile">Profile</Link>
          <a href="#" onClick={(e) => { e.preventDefault(); handleLogout(); }}>
            Logout
          </a>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
