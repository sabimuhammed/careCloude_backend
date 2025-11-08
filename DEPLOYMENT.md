# 🚀 Free Deployment Guide for CareCloud

## Option 1: Railway (Recommended - Easiest)

### Prerequisites
- GitHub account
- Railway account (free at railway.app)

### Steps:

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/carecloud.git
   git push -u origin main
   ```

2. **Deploy on Railway:**
   - Go to [railway.app](https://railway.app)
   - Sign up with GitHub
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway will automatically detect Django and deploy

3. **Set Environment Variables:**
   - In Railway dashboard, go to Variables
   - Add: `SECRET_KEY` = `your-secret-key-here`
   - Add: `DJANGO_SETTINGS_MODULE` = `discount_card_system.production_settings`

4. **Your app will be live at:** `https://your-app-name.railway.app`

## Option 2: Render (Popular Choice)

### Steps:

1. **Push to GitHub** (same as above)

2. **Deploy on Render:**
   - Go to [render.com](https://render.com)
   - Sign up with GitHub
   - Click "New Web Service"
   - Connect your repository
   - Use these settings:
     - **Build Command:** `pip install -r requirements.txt && python3 manage.py migrate`
     - **Start Command:** `gunicorn discount_card_system.wsgi:application`
     - **Environment:** `Python 3`
     - **Environment Variables:**
       - `SECRET_KEY` = `your-secret-key-here`
       - `DJANGO_SETTINGS_MODULE` = `discount_card_system.production_settings`

3. **Your app will be live at:** `https://your-app-name.onrender.com`

## Option 3: PythonAnywhere (Beginner Friendly)

### Steps:

1. **Sign up at [pythonanywhere.com](https://pythonanywhere.com)**

2. **Upload your code:**
   - Use the Files tab to upload your project
   - Or clone from GitHub

3. **Create a Web App:**
   - Go to Web tab
   - Click "Add a new web app"
   - Choose Django
   - Select your project directory

4. **Configure:**
   - Set source code directory
   - Set WSGI file: `discount_card_system/wsgi.py`
   - Add environment variables in Web tab

5. **Your app will be live at:** `https://yourusername.pythonanywhere.com`

## Option 4: Heroku (Classic)

### Steps:

1. **Install Heroku CLI:**
   ```bash
   brew install heroku/brew/heroku  # macOS
   ```

2. **Login to Heroku:**
   ```bash
   heroku login
   ```

3. **Create Heroku App:**
   ```bash
   heroku create your-app-name
   ```

4. **Set Environment Variables:**
   ```bash
   heroku config:set SECRET_KEY=your-secret-key-here
   heroku config:set DJANGO_SETTINGS_MODULE=discount_card_system.production_settings
   ```

5. **Deploy:**
   ```bash
   git push heroku main
   heroku run python manage.py migrate
   ```

6. **Your app will be live at:** `https://your-app-name.herokuapp.com`

## 🔧 Environment Variables to Set

For all platforms, set these environment variables:

```bash
SECRET_KEY=your-very-secret-key-here
DJANGO_SETTINGS_MODULE=discount_card_system.production_settings
DEBUG=False
```

## 📝 Quick Start Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
python3 manage.py migrate

# Create superuser
python3 manage.py createsuperuser

# Collect static files
python3 manage.py collectstatic --noinput

# Test locally with production settings
python3 manage.py runserver --settings=discount_card_system.production_settings
```

## 🌐 Access Your Deployed App

Once deployed, your API will be available at:
- **API Documentation:** `https://your-app-url/api/docs/`
- **Admin Panel:** `https://your-app-url/admin/`
- **API Endpoints:** `https://your-app-url/api/`

## 🆓 Free Tier Limits

- **Railway:** 500 hours/month, $5 credit
- **Render:** 750 hours/month, sleeps after inactivity
- **PythonAnywhere:** 1 web app, 512MB storage
- **Heroku:** No free tier (paid only)

## 🎯 Recommendation

**Start with Railway** - it's the easiest and most reliable free option with good performance and automatic deployments from GitHub.
