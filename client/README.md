# Client

React web app for NovaDrive with Firebase authentication.

## Setup

```bash
npm install
```

## Configuration

`.env` file is already configured with your Firebase credentials.

To change coordinator URL:
```env
VITE_API_URL=http://your-coordinator-ip:8000
```

## Run

Development:
```bash
npm run dev
```

Production build:
```bash
npm run build
npm run preview
```

Quick start script:
```bash
start.bat
```

## Authentication

Three sign-in methods enabled:

**Email/Password**
- Sign up with email and password
- Or sign in with existing account

**Phone**
- Enter phone with country code (+1234567890)
- Receive OTP via SMS
- Enter verification code

**Google**
- One-click sign-in with Google account

## Features

- Upload files (split into 1MB chunks automatically)
- Download files (reassembled automatically)
- View all your files
- Delete files
- Real-time system monitoring
- Node health status
- Storage usage stats

## Firebase Setup

Your Firebase is already configured. If you need to change projects:

1. Create new Firebase project
2. Enable Email/Password, Phone, and Google auth
3. Update values in `.env`

## Usage

1. Open http://localhost:5173
2. Login with any of the three methods
3. Upload/download files
4. Monitor system in right panel
5. Logout when done

Built with Vite, React, Firebase, and Axios.
