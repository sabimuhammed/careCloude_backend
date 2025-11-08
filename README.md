# CareCloud Discount Card System

A comprehensive Django REST API for managing discount cards, customers, businesses, and redemptions.

## 🚀 Quick Deploy (5 Minutes)

**Want to host this for FREE?** Your project is deployment-ready!

1. **Push to GitHub** → 2. **Deploy on Railway** → 3. **Your API is live!**
   
   [📖 See detailed deployment guide below](#-free-deployment-options) | [⚡ Quick Railway guide](QUICK_DEPLOY.md)

**Live Demo:** Once deployed, your API will be available at `https://your-app.railway.app/api/docs/`

## 🏥 Overview

CareCloud is a discount card management system that allows customers to receive discounts at various businesses (hospitals, restaurants, shops) using their family cards. The system tracks redemptions, manages customer families, and provides role-based access control.

## 🚀 Features

- **Multi-role Authentication**: SuperAdmin, BaseAdmin, Business, and Customer roles
- **JWT Authentication**: Secure token-based authentication
- **Family Management**: Customers can add family members to their accounts
- **Business Management**: Businesses can set discount percentages
- **Redemption Tracking**: Track discount usage with validation
- **Soft Deletes**: Data preservation with is_active flags
- **Comprehensive Validation**: Business logic validation throughout
- **API Documentation**: Auto-generated Swagger/OpenAPI documentation
- **Comprehensive Testing**: Full test suite for models, views, and APIs

## 🏗️ Architecture

### Models
- **User**: Custom user model with role-based permissions
- **Business**: Business entities with discount percentages
- **Customer**: Family-based customer accounts with unique family IDs
- **FamilyMember**: Family members linked to customers
- **Redemption**: Discount usage tracking

### User Roles
1. **SUPERADMIN**: Full system access, can manage users and businesses
2. **BASEADMIN**: Mid-level administrative permissions
3. **BUSINESS**: Business owners who offer discounts
4. **CUSTOMER**: End users who use discount cards

## 📋 Requirements

- Python 3.8+
- Django 5.2.6
- Django REST Framework 3.16.1
- SQLite (development) / PostgreSQL (production)

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd careCloude
   ```

2. **Create and activate virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## 📚 API Documentation

Once the server is running, you can access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

## 🔐 Authentication

The API uses JWT (JSON Web Tokens) for authentication:

### Obtain Token
```bash
POST /api/token/
{
    "username": "your_username",
    "password": "your_password"
}
```

### Refresh Token
```bash
POST /api/token/refresh/
{
    "refresh": "your_refresh_token"
}
```

### Using Tokens
Include the access token in the Authorization header:
```
Authorization: Bearer <access_token>
```

## 📖 API Endpoints

### Registration (Public)
- `POST /api/register/customer/` - Register a new customer
- `POST /api/register/business/` - Register a new business

### Authentication
- `POST /api/token/` - Obtain JWT token pair
- `POST /api/token/refresh/` - Refresh access token

### Users (SuperAdmin Only)
- `GET /api/users/` - List all users
- `POST /api/users/` - Create a new user
- `GET /api/users/{id}/` - Retrieve a user
- `PUT /api/users/{id}/` - Update a user
- `DELETE /api/users/{id}/` - Delete a user

### Businesses
- `GET /api/businesses/` - List all businesses
- `POST /api/businesses/` - Create a new business (SuperAdmin only)
- `GET /api/businesses/{id}/` - Retrieve a business
- `PUT /api/businesses/{id}/` - Update a business
- `DELETE /api/businesses/{id}/` - Soft delete a business

### Customers
- `GET /api/customers/` - List all customers
- `POST /api/customers/` - Create a new customer
- `GET /api/customers/{id}/` - Retrieve a customer
- `PUT /api/customers/{id}/` - Update a customer
- `DELETE /api/customers/{id}/` - Soft delete a customer

### Family Members
- `GET /api/family-members/` - List family members (customers see only their own)
- `POST /api/family-members/` - Add a family member
- `GET /api/family-members/{id}/` - Retrieve a family member
- `PUT /api/family-members/{id}/` - Update a family member
- `DELETE /api/family-members/{id}/` - Soft delete a family member

### Redemptions
- `GET /api/redemptions/` - List all redemptions
- `POST /api/redemptions/` - Create a new redemption
- `GET /api/redemptions/{id}/` - Retrieve a redemption
- `PUT /api/redemptions/{id}/` - Update a redemption
- `DELETE /api/redemptions/{id}/` - Delete a redemption

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
python manage.py test

# Run specific test modules
python manage.py test core.tests
python manage.py test core.test_api

# Run with coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
```

## 🔍 Example Usage

### 1. Register a Customer
```bash
curl -X POST http://localhost:8000/api/register/customer/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "phone": "+1234567890",
    "username": "johndoe",
    "password": "securepass123"
  }'
```

### 2. Register a Business
```bash
curl -X POST http://localhost:8000/api/register/business/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "City Hospital",
    "business_type": "hospital",
    "discount_percentage": 15.0,
    "username": "cityhospital",
    "password": "securepass123"
  }'
```

### 3. Create a Redemption
```bash
curl -X POST http://localhost:8000/api/redemptions/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "customer": 1,
    "business": 1,
    "bill_amount": 100.00,
    "discounted_amount": 15.00
  }'
```

## 🛡️ Validation & Business Logic

The system includes comprehensive validation:

- **User Registration**: Username format, email uniqueness, password strength
- **Business Data**: Discount percentage limits (0-100%), name format validation
- **Customer Data**: Family ID format (FAM001), phone number validation
- **Family Members**: Age limits, relation choices, phone validation
- **Redemptions**: Bill amount validation, discount calculation verification

## 🔧 Configuration

### Environment Variables
Create a `.env` file for production settings:
```
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=your-domain.com
DATABASE_URL=postgresql://user:pass@localhost/dbname
```

### JWT Settings
```python
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}
```

## 🚀 Free Deployment Options

### 🆓 Host Your App for FREE!

Your CareCloud project is ready for deployment with multiple free hosting options:

#### **1. Railway (Recommended - Easiest)**
- **Cost:** Free (500 hours/month + $5 credit)
- **Setup Time:** 5 minutes
- **Best For:** Beginners, automatic deployments

**Quick Deploy Steps:**
1. Push your code to GitHub
2. Go to [railway.app](https://railway.app)
3. Sign up with GitHub
4. Click "New Project" → "Deploy from GitHub repo"
5. Select your repository
6. Add environment variables:
   ```
   SECRET_KEY = your-secret-key-here
   DJANGO_SETTINGS_MODULE = discount_card_system.production_settings
   ```
7. Your app will be live at: `https://your-app-name.railway.app`

#### **2. Render (Popular Choice)**
- **Cost:** Free (750 hours/month, sleeps after inactivity)
- **Setup Time:** 10 minutes
- **Best For:** Popular choice, good performance

**Deploy Steps:**
1. Go to [render.com](https://render.com)
2. Sign up with GitHub
3. Click "New Web Service"
4. Connect your repository
5. Use these settings:
   - **Build Command:** `pip install -r requirements.txt && python manage.py migrate`
   - **Start Command:** `gunicorn discount_card_system.wsgi:application`
   - **Environment:** `Python 3`
6. Add environment variables (same as Railway)

#### **3. PythonAnywhere (Beginner Friendly)**
- **Cost:** Free (1 web app, 512MB storage)
- **Setup Time:** 15 minutes
- **Best For:** Learning, simple interface

**Deploy Steps:**
1. Sign up at [pythonanywhere.com](https://pythonanywhere.com)
2. Upload your code via Files tab
3. Create a new Web App (Django)
4. Configure source code directory and WSGI file
5. Add environment variables in Web tab

#### **4. Heroku (Enterprise Features)**
- **Cost:** Paid only (no free tier anymore)
- **Setup Time:** 10 minutes
- **Best For:** Enterprise features

**Deploy Steps:**
1. Install Heroku CLI
2. `heroku login`
3. `heroku create your-app-name`
4. Set environment variables
5. `git push heroku main`

### 🔧 Environment Variables for All Platforms

Set these environment variables on your hosting platform:

```bash
SECRET_KEY=your-very-secret-key-here
DJANGO_SETTINGS_MODULE=discount_card_system.production_settings
DEBUG=False
```

### 📁 Deployment Files Included

Your project includes these deployment-ready files:
- `Procfile` - Tells hosting platforms how to run your app
- `runtime.txt` - Specifies Python version
- `requirements.txt` - All dependencies including deployment packages
- `production_settings.py` - Production-optimized Django settings
- `DEPLOYMENT.md` - Comprehensive deployment guide
- `QUICK_DEPLOY.md` - 5-minute Railway deployment guide
- `deploy.py` - Automated deployment preparation script

### 🎯 Recommended Deployment Flow

**For Beginners (Railway):**
1. Push code to GitHub
2. Deploy on Railway (5 minutes)
3. Your API is live!

**For Advanced Users:**
1. Choose your preferred platform
2. Follow the detailed guide in `DEPLOYMENT.md`
3. Customize as needed

### 🌐 Access Your Deployed App

Once deployed, your API will be available at:
- **API Documentation:** `https://your-app-url/api/docs/`
- **Admin Panel:** `https://your-app-url/admin/`
- **API Endpoints:** `https://your-app-url/api/`

### 💰 Cost Summary

| Platform | Free Tier | Best For |
|----------|-----------|----------|
| Railway | 500 hours/month + $5 credit | Beginners, ease of use |
| Render | 750 hours/month | Popular choice |
| PythonAnywhere | 1 web app, 512MB | Learning, simple interface |
| Heroku | Paid only | Enterprise features |

### 🚀 Production Checklist

- [x] Set `DEBUG = False` in production settings
- [x] Configure `ALLOWED_HOSTS` for your domain
- [x] Set up static file serving with WhiteNoise
- [x] Use environment variables for secrets
- [x] Configure proper logging
- [x] Set up database (SQLite for free tiers, PostgreSQL for production)
- [x] Test deployment locally with production settings

### 🐳 Docker Deployment (Optional)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
RUN python manage.py migrate
RUN python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["gunicorn", "discount_card_system.wsgi:application"]
```

### 🔧 Local Testing with Production Settings

Test your production setup locally:

```bash
# Install deployment dependencies
pip install gunicorn whitenoise dj-database-url

# Run with production settings
python manage.py runserver --settings=discount_card_system.production_settings

# Collect static files
python manage.py collectstatic --noinput

# Run deployment script
python deploy.py
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support & Troubleshooting

### Common Issues

#### **"command not found: python" Error**
If you get this error, try:
```bash
# Use python3 instead of python
python3 manage.py runserver

# Or check if Python is installed
which python3

# On macOS, you might need to install Python
brew install python3
```

#### **Virtual Environment Issues**
```bash
# Make sure you're in the project directory
cd /Users/sabeeh/Documents/careCloude

# Activate virtual environment
source venv/bin/activate

# You should see (venv) in your prompt
# Then try running commands
python manage.py runserver
```

#### **Deployment Issues**
- Check that all environment variables are set correctly
- Ensure your GitHub repository is public
- Verify your requirements.txt is complete
- Check hosting platform logs for specific errors

#### **Database Issues**
```bash
# Reset database (if needed)
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

### Getting Help

For support, please:
1. Check this troubleshooting section
2. Review the deployment logs on your hosting platform
3. Open an issue in the repository with:
   - Your hosting platform
   - Error messages
   - Steps to reproduce the issue

## 🔄 Changelog

### v1.0.0
- Initial release
- Complete API implementation
- JWT authentication
- Role-based permissions
- Comprehensive validation
- API documentation
- Full test suite
