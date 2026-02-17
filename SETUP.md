# Setup Instructions

Complete setup guide for the Biometric Authentication System.

## Quick Start

### Prerequisites

- **Python 3.8+** - [Download](https://www.python.org/downloads/)
- **Node.js 16+** - [Download](https://nodejs.org/)
- **MongoDB Atlas Account** - [Sign up](https://www.mongodb.com/cloud/atlas) (Free tier available)
- **Git** - [Download](https://git-scm.com/)

### Step 1: Clone/Download Project

```bash
# If using git
git clone <repository-url>
cd biometric_system

# Or extract the project files to a directory
```

### Step 2: Set Up MongoDB Atlas

1. Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
2. Create a free account
3. Create a new cluster (choose free tier M0)
4. Create a database user:
   - Go to "Database Access"
   - Click "Add New Database User"
   - Choose "Password" authentication
   - Save username and password
5. Whitelist IP address:
   - Go to "Network Access"
   - Click "Add IP Address"
   - Click "Allow Access from Anywhere" (for development) or add your IP
6. Get connection string:
   - Go to "Clusters" → "Connect"
   - Choose "Connect your application"
   - Copy the connection string
   - Replace `<password>` with your database user password

### Step 3: Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
# Copy .env.example and fill in your values
# Windows:
copy .env.example .env
# macOS/Linux:
cp .env.example .env
```

Edit `.env` file:
```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/biometric_db?retryWrites=true&w=majority
JWT_SECRET_KEY=your-super-secret-jwt-key-change-this-in-production
ENCRYPTION_KEY=your-32-byte-encryption-key-here!!
FLASK_ENV=development
FLASK_DEBUG=True
```

**Generate secure keys:**
```python
# Run Python
python
>>> import secrets
>>> secrets.token_urlsafe(32)  # For JWT_SECRET_KEY
>>> secrets.token_urlsafe(32)  # For ENCRYPTION_KEY
```

### Step 4: Frontend Setup

```bash
# Navigate to frontend directory
cd ../frontend

# Install dependencies
npm install

# Create .env file (optional, defaults to http://localhost:5000)
# Windows:
echo REACT_APP_API_URL=http://localhost:5000 > .env
# macOS/Linux:
echo "REACT_APP_API_URL=http://localhost:5000" > .env
```

### Step 5: Run the Application

**Terminal 1 - Backend:**
```bash
cd backend
python app.py
```

Backend should start on `http://localhost:5000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm start
```

Frontend should start on `http://localhost:3000`

### Step 6: Test the Application

1. Open browser: `http://localhost:3000`
2. Click "Register here"
3. Fill in registration form
4. Click "Capture Fingerprint" (simulated)
5. Click "Register"
6. You should be redirected to the home page
7. Try logging out and logging back in

## Verification

### Check Backend Health

```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected"
}
```

### Test Registration

```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "Test1234",
    "profile": {
      "first_name": "Test",
      "last_name": "User"
    },
    "fingerprint_data": {
      "minutiae_count": 30,
      "ridge_count": 150
    }
  }'
```

## Troubleshooting

### Backend Issues

**Database Connection Error:**
- Verify MongoDB URI in `.env`
- Check IP whitelist in MongoDB Atlas
- Ensure database user password is correct

**Import Errors:**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt` again
- Check Python version: `python --version` (should be 3.8+)

**Port Already in Use:**
- Change port in `.env`: `PORT=5001`
- Or kill process using port 5000

### Frontend Issues

**npm install fails:**
- Clear npm cache: `npm cache clean --force`
- Delete `node_modules` and `package-lock.json`
- Run `npm install` again

**API Connection Error:**
- Verify backend is running
- Check `REACT_APP_API_URL` in frontend `.env`
- Check CORS configuration in backend

**Build Errors:**
- Update Node.js to latest LTS version
- Clear build cache: `rm -rf node_modules/.cache`

### Common Issues

**"Authentication required" error:**
- Token may have expired
- Clear browser localStorage
- Login again

**Fingerprint verification fails:**
- This is expected with mock data
- In production, use real fingerprint scanner
- Adjust similarity threshold in `backend/app.py`

## Development Tips

### Backend Development

- Enable debug mode: `FLASK_DEBUG=True` in `.env`
- Use Flask's auto-reload: Already enabled in `app.py`
- Check logs in terminal for errors

### Frontend Development

- React hot-reload is enabled by default
- Check browser console for errors
- Use React DevTools extension

### Database Management

- Use MongoDB Compass for GUI
- Or use MongoDB Atlas web interface
- View collections: `users`

## Next Steps

1. **Customize UI:** Edit files in `frontend/src/pages/`
2. **Add Features:** Extend API in `backend/app.py`
3. **Integrate Real Scanner:** Replace mock data in `frontend/src/utils/fingerprint.js`
4. **Deploy:** Follow `DEPLOYMENT.md` guide

## Support

- Check `ARCHITECTURE.md` for system design
- Check `DEPLOYMENT.md` for production deployment
- Review code comments for implementation details
