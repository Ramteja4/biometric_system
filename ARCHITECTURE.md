# System Architecture

## Overview

The Biometric Authentication System is a cloud-based, multi-factor authentication solution that combines traditional email/password authentication with fingerprint verification.

## Architecture Diagram

```
┌─────────────────┐
│   React Client  │
│   (Frontend)    │
└────────┬────────┘
         │ HTTPS
         │
┌────────▼────────┐
│   Flask API     │
│   (Backend)     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│ MongoDB│ │  JWT │
│ Atlas  │ │ Token│
└────────┘ └──────┘
```

## Components

### 1. Frontend (React)

**Location:** `frontend/`

**Responsibilities:**
- User interface rendering
- Fingerprint capture simulation
- API communication
- Authentication state management
- Route protection

**Key Files:**
- `src/pages/` - Page components (Login, Register, Home, Profile)
- `src/components/` - Reusable components
- `src/context/AuthContext.js` - Authentication state
- `src/services/api.js` - API client
- `src/utils/fingerprint.js` - Fingerprint utilities

### 2. Backend (Flask)

**Location:** `backend/`

**Responsibilities:**
- API endpoint handling
- Authentication logic
- Fingerprint template processing
- Database operations
- Security enforcement

**Key Files:**
- `app.py` - Main Flask application and routes
- `auth.py` - Authentication service (JWT, password hashing)
- `encryption.py` - AES-256 encryption for templates
- `fingerprint.py` - Fingerprint template processing
- `models.py` - Database models and operations

### 3. Database (MongoDB Atlas)

**Responsibilities:**
- User data storage
- Encrypted fingerprint template storage
- Profile information
- Authentication metadata

**Schema:**
```javascript
{
  _id: ObjectId,
  email: String (unique, indexed),
  password_hash: String (bcrypt),
  profile: {
    first_name: String,
    last_name: String,
    phone: String,
    created_at: DateTime
  },
  fingerprint_template: String (encrypted),
  fingerprint_enrolled: Boolean,
  created_at: DateTime,
  updated_at: DateTime,
  last_login: DateTime
}
```

## Authentication Flow

### Registration Flow

```
1. User submits registration form
   ↓
2. Frontend captures fingerprint
   ↓
3. POST /api/register
   ↓
4. Backend validates input
   ↓
5. Hash password (bcrypt)
   ↓
6. Process fingerprint → template
   ↓
7. Encrypt template (AES-256)
   ↓
8. Store in MongoDB
   ↓
9. Generate JWT token
   ↓
10. Return token to frontend
```

### Login Flow

```
1. User submits email/password
   ↓
2. POST /api/login
   ↓
3. Verify password
   ↓
4. Generate JWT token (first factor)
   ↓
5. Return token + fingerprint_required flag
   ↓
6. Frontend prompts for fingerprint
   ↓
7. POST /api/verify-fingerprint
   ↓
8. Decrypt stored template
   ↓
9. Process new fingerprint
   ↓
10. Calculate similarity score
   ↓
11. If match (≥75%): Generate new JWT
   ↓
12. Grant access
```

## Security Architecture

### Encryption Layers

1. **Password Hashing**
   - Algorithm: bcrypt
   - Salt: Auto-generated per password
   - Rounds: Default (10)

2. **Biometric Template Encryption**
   - Algorithm: AES-256 (Fernet)
   - Key Derivation: PBKDF2-HMAC-SHA256
   - Key Storage: Environment variable
   - Template Format: JSON string → Encrypted → Base64

3. **JWT Tokens**
   - Algorithm: HS256
   - Expiration: 24 hours
   - Storage: HTTP-only cookies (recommended) or localStorage
   - Claims: user_id, email, exp, iat

### Data Flow Security

```
Raw Fingerprint Data
    ↓
Feature Extraction
    ↓
Template Generation (JSON)
    ↓
AES-256 Encryption
    ↓
Base64 Encoding
    ↓
MongoDB Storage
```

**Key Security Principles:**
- No raw fingerprint images stored
- Templates cannot be reverse-engineered
- Encryption keys never stored with data
- Passwords never stored in plaintext
- JWT tokens expire automatically

## API Endpoints

### Public Endpoints

- `POST /api/register` - User registration
- `POST /api/login` - Email/password login
- `GET /api/health` - Health check

### Protected Endpoints (Require JWT)

- `POST /api/verify-fingerprint` - Fingerprint verification
- `GET /api/profile` - Get user profile
- `GET /api/home` - Dashboard data
- `POST /api/enroll-fingerprint` - Enroll/update fingerprint

## Fingerprint Matching Algorithm

### Similarity Calculation

The system uses a weighted similarity algorithm:

1. **Minutiae Count** (20% weight)
   - Compare number of minutiae points
   - Tolerance: Relative difference

2. **Ridge Count** (20% weight)
   - Compare ridge patterns
   - Tolerance: Relative difference

3. **Core Points** (30% weight)
   - Geometric matching of core points
   - Threshold: 5 pixels

4. **Delta Points** (20% weight)
   - Geometric matching of delta points
   - Threshold: 5 pixels

5. **Quality Score** (10% weight)
   - Compare scan quality
   - Tolerance: Relative difference

**Match Threshold:** 75% similarity required

## Scalability Considerations

### Current Architecture
- Single Flask instance
- Direct MongoDB connection
- In-memory session management

### Scaling Options

1. **Horizontal Scaling**
   - Multiple Flask instances behind load balancer
   - Shared session store (Redis)
   - Database connection pooling

2. **Database Scaling**
   - MongoDB replica sets
   - Read replicas for queries
   - Sharding for large datasets

3. **Caching**
   - Redis for session storage
   - Cache frequently accessed user data
   - Template matching cache

## Error Handling

### Frontend
- Try-catch blocks for API calls
- User-friendly error messages
- Automatic token refresh on 401
- Redirect to login on authentication failure

### Backend
- Input validation on all endpoints
- Proper HTTP status codes
- Error logging
- Graceful error responses

## Testing Strategy

### Unit Tests
- Authentication functions
- Encryption/decryption
- Fingerprint matching algorithm
- Template generation

### Integration Tests
- API endpoint testing
- Database operations
- End-to-end authentication flow

### Security Tests
- Password strength validation
- JWT token validation
- Encryption key security
- SQL injection prevention (N/A for MongoDB)
- XSS prevention

## Future Enhancements

1. **Real Fingerprint Scanner Integration**
   - SDK integration for hardware scanners
   - Multiple fingerprint enrollment
   - Fingerprint quality assessment

2. **Advanced Security**
   - Rate limiting
   - IP whitelisting
   - Two-factor authentication (SMS/Email)
   - Biometric liveness detection

3. **Performance**
   - Template indexing for faster matching
   - Caching layer
   - Async processing

4. **Features**
   - Password reset
   - Account recovery
   - Audit logging
   - Admin dashboard
