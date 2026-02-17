# Deployment Guide

This guide explains how to deploy the Biometric Authentication System to production.

## Prerequisites

- Python 3.8+ installed
- Node.js 16+ and npm installed
- MongoDB Atlas account (or other MongoDB cloud instance)
- Domain name (optional, for production)

## Backend Deployment

### 1. Set Up MongoDB Atlas

1. Create a MongoDB Atlas account at https://www.mongodb.com/cloud/atlas
2. Create a new cluster (free tier available)
3. Create a database user with read/write permissions
4. Whitelist your IP address (or use 0.0.0.0/0 for all IPs in development)
5. Get your connection string from "Connect" → "Connect your application"

### 2. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/biometric_db?retryWrites=true&w=majority
JWT_SECRET_KEY=your-super-secret-jwt-key-minimum-32-characters-long
ENCRYPTION_KEY=your-32-byte-encryption-key-for-aes-256!!
FLASK_ENV=production
FLASK_DEBUG=False
PORT=5000
```

**Important Security Notes:**
- Generate strong, random keys for `JWT_SECRET_KEY` and `ENCRYPTION_KEY`
- Never commit `.env` file to version control
- Use different keys for development and production

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Run Backend Server

**Development:**
```bash
python app.py
```

**Production (using Gunicorn):**
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## Frontend Deployment

### 1. Configure API URL

Create a `.env` file in the `frontend/` directory:

```env
REACT_APP_API_URL=http://localhost:5000
```

For production, replace with your backend URL:
```env
REACT_APP_API_URL=https://api.yourdomain.com
```

### 2. Install Dependencies

```bash
cd frontend
npm install
```

### 3. Build for Production

```bash
npm run build
```

This creates an optimized production build in `frontend/build/`.

### 4. Serve Frontend

**Development:**
```bash
npm start
```

**Production (using serve):**
```bash
npm install -g serve
serve -s build -l 3000
```

## Cloud Deployment Options

### Option 1: Heroku

#### Backend on Heroku

1. Install Heroku CLI
2. Create `Procfile` in `backend/`:
   ```
   web: gunicorn -w 4 -b 0.0.0.0:$PORT app:app
   ```
3. Deploy:
   ```bash
   cd backend
   heroku create your-app-name
   heroku config:set MONGODB_URI=your_mongodb_uri
   heroku config:set JWT_SECRET_KEY=your_secret_key
   heroku config:set ENCRYPTION_KEY=your_encryption_key
   git push heroku main
   ```

#### Frontend on Heroku

1. Create `Procfile` in `frontend/`:
   ```
   web: npm install -g serve && serve -s build -l $PORT
   ```
2. Deploy:
   ```bash
   cd frontend
   npm run build
   heroku create your-frontend-name
   git push heroku main
   ```

### Option 2: AWS

#### Backend on AWS Elastic Beanstalk

1. Install EB CLI
2. Initialize:
   ```bash
   cd backend
   eb init -p python-3.8
   eb create biometric-backend
   ```
3. Set environment variables in AWS Console
4. Deploy: `eb deploy`

#### Frontend on AWS S3 + CloudFront

1. Build frontend: `npm run build`
2. Upload `build/` contents to S3 bucket
3. Configure CloudFront distribution
4. Set up custom domain

### Option 3: DigitalOcean

#### Backend on App Platform

1. Connect GitHub repository
2. Select Python buildpack
3. Configure environment variables
4. Deploy

#### Frontend on App Platform

1. Connect GitHub repository
2. Select Node.js buildpack
3. Build command: `npm run build`
4. Run command: `serve -s build -l $PORT`

## Security Checklist

- [ ] Use HTTPS in production
- [ ] Set strong, unique JWT_SECRET_KEY
- [ ] Set strong, unique ENCRYPTION_KEY
- [ ] Configure CORS properly (restrict origins)
- [ ] Enable MongoDB authentication
- [ ] Use MongoDB IP whitelisting
- [ ] Enable rate limiting on API endpoints
- [ ] Set up monitoring and logging
- [ ] Regular security updates
- [ ] Backup database regularly

## Monitoring

### Health Check Endpoint

The backend provides a health check endpoint:
```
GET /api/health
```

Use this for monitoring and load balancer health checks.

### Logging

Configure logging in production:
- Use structured logging (JSON format)
- Log authentication attempts
- Monitor failed login attempts
- Set up alerts for suspicious activity

## Scaling Considerations

- Use connection pooling for MongoDB
- Implement Redis for session management (optional)
- Use load balancer for multiple backend instances
- Enable CDN for frontend assets
- Consider database read replicas for high traffic

## Troubleshooting

### Backend Issues

- Check MongoDB connection string
- Verify environment variables are set
- Check logs for errors
- Ensure port is not already in use

### Frontend Issues

- Verify API URL is correct
- Check CORS configuration
- Clear browser cache
- Check browser console for errors

## Support

For issues or questions, refer to the main README.md file.
