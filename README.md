# 🎯 Referral App Prototype

A beautiful and simple referral app built with Flutter, FastAPI, PostgreSQL, and AI analytics.

## 🏗️ Architecture

- **Frontend**: Flutter with Material 3 design
- **Backend**: FastAPI with PostgreSQL
- **Database**: PostgreSQL running in Docker
- **AI Agent**: Python with Gemini API for natural language Q&A

## 🚀 Quick Start

### 1. Start PostgreSQL Database

```bash
# Start PostgreSQL in Docker
docker-compose up -d postgres

# Or run directly with Docker
docker run --name referral_postgres -e POSTGRES_DB=referral_db -e POSTGRES_USER=postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres:15
```

### 2. Start FastAPI Backend

```bash
cd backend
pip install -r requirements.txt
python main.py
```

The API will be available at `http://localhost:8000`

### 3. Start Flutter App

```bash
# Install Flutter dependencies
flutter pub get

# First time running you might need to create a supported device
# Enable web support
flutter create --platforms=web .

# Run the app
flutter run -d chrome
```

### 4. Set up AI Data Agent

```bash
cd ai_agent
pip install -r requirements.txt

# Copy environment file and add your Gemini API key
cp env_example.txt .env
# Edit .env and add: GEMINI_API_KEY=your_actual_api_key

# Run the AI agent
python data_agent.py
```

## 📱 Features

### Flutter Frontend
- **Login/Signup**: Clean Material 3 UI with email/password authentication
- **Dashboard**: Shows referral code, progress bar, and sharing functionality
- **Beautiful Design**: Rounded cards, soft shadows, smooth animations
- **Share Integration**: Native share sheet for referral codes

### FastAPI Backend
- **Authentication**: Simple token-based auth (UUID tokens)
- **User Management**: Signup/login with bcrypt password hashing
- **Referral System**: Track referrals with unique codes
- **RESTful API**: Clean endpoints for all operations

### AI Data Agent
- **Natural Language Q&A**: Ask questions about your referral data
- **Key Metrics**: Conversion rates, churn risk, growth forecasting
- **Smart Analytics**: Linear trend analysis and predictions
- **Gemini Integration**: AI-powered insights and recommendations

## 🔗 API Endpoints

- `POST /signup` - Create new user account
- `POST /login` - Authenticate user
- `GET /user` - Get current user data
- `POST /referral` - Submit a referral
- `GET /referrals` - Get user's referrals

## 🤖 AI Agent Usage

The AI agent can answer questions like:
- "What's my referral conversion rate?"
- "How many referrals did I get this month?"
- "Forecast next month's growth"
- "What's my churn risk?"
- "Show me a summary report"

## 🎨 Design Philosophy

- **Minimal but Polished**: Clean UI with purposeful animations
- **Material 3**: Modern design system with consistent theming
- **2-Color Palette**: Primary (Indigo) + Accent for simplicity
- **Professional**: Business-ready interface, not raw boilerplate

## 📊 Database Schema

```sql
users:
- id (Primary Key)
- email (Unique)
- password_hash
- referral_code (Unique)
- created_at

referrals:
- id (Primary Key)
- referrer_id (Foreign Key)
- referred_email
- timestamp
```

## 🛠️ Development Notes

- No startup scripts or complex setup
- No tests (as requested)
- Minimal code with maximum functionality
- Clear separation of concerns
- Production-ready architecture

## 📝 Environment Variables

For the AI agent, create a `.env` file in the `ai_agent` directory:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

## 🎯 Next Steps

1. Get your Gemini API key from Google AI Studio
2. Start PostgreSQL with Docker
3. Run the FastAPI backend
4. Launch the Flutter app
5. Test the AI agent with sample data

Enjoy your beautiful referral app! 🚀
