# Secure Fingerprint Authentication System

A complete multi-factor authentication system that combines email/password credentials with fingerprint verification for enhanced security.

## Features

- **User Registration**: Email, password, and fingerprint enrollment
- **Multi-Factor Authentication**: Email/password + fingerprint verification
- **Secure Storage**: Encrypted biometric templates (no raw images)
- **Cloud-Based**: MongoDB Atlas integration
- **JWT Authentication**: Secure token-based access control
- **Modern UI**: React-based responsive interface

## Project Structure

```
biometric_system/
├── backend/                 # Flask API server
│   ├── app.py              # Main application
│   ├── models.py            # Database models
│   ├── auth.py              # Authentication logic
│   ├── fingerprint.py       # Fingerprint processing
│   ├── encryption.py        # Encryption utilities
│   └── requirements.txt     # Python dependencies
├── frontend/                # React application
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API services
│   │   └── utils/           # Utilities
│   └── package.json
├── .env.example            # Environment variables template
└── README.md
```

## Technology Stack

- **Frontend**: React, HTML5, CSS3, JavaScript
- **Backend**: Python Flask
- **Database**: MongoDB Atlas (cloud)
- **Security**: JWT, AES encryption, bcrypt hashing
- **Biometric**: WebAuthn API / FingerprintJS

## Installation

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

## Environment Variables

Create a `.env` file in the backend directory:

```
MONGODB_URI=your_mongodb_atlas_connection_string
JWT_SECRET_KEY=your_secret_key
ENCRYPTION_KEY=your_32_byte_encryption_key
```

## Security Features

- Biometric templates encrypted with AES-256
- Passwords hashed with bcrypt
- JWT tokens for session management
- No raw fingerprint images stored
- Secure API endpoints with authentication middleware

## API Endpoints

- `POST /api/register` - User registration
- `POST /api/login` - User login (email/password)
- `POST /api/verify-fingerprint` - Fingerprint verification
- `GET /api/profile` - Get user profile
- `GET /api/home` - Protected home route

## License

MIT License
