# SkyReels Video Platform 🎬

A full-stack AI video generation platform powered by SkyReels V2 model with user authentication, dashboard, and comprehensive video management.

## ✨ Features

- 🔐 **User Authentication** - Secure registration and login with JWT tokens
- 📊 **Dashboard** - Overview of generated videos and usage statistics
- 🎥 **Video Generation** - Text-to-Video, Image-to-Video, and Long Video modes
- ⚙️ **Settings** - API configuration and user preferences
- 📜 **Video History** - Track and manage all generated videos
- 🎨 **Modern UI** - Responsive design with dark theme

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Supabase account ([supabase.com](https://supabase.com))
- apifree.ai API key ([apifree.ai](https://www.apifree.ai))

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Vilas8/skyreels-video-platform.git
cd skyreels-video-platform
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your actual credentials
```

5. **Set up Supabase database**

Run this SQL in your Supabase SQL editor:

```sql
-- Create users table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    api_key VARCHAR(255),
    credits INT DEFAULT 100,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Create videos table
CREATE TABLE videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255),
    prompt TEXT NOT NULL,
    model_id VARCHAR(100),
    resolution VARCHAR(10),
    num_frames INT,
    status VARCHAR(50) DEFAULT 'pending',
    video_url TEXT,
    thumbnail_url TEXT,
    duration INT,
    created_at TIMESTAMP DEFAULT NOW(),
    completed_at TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_videos_user_id ON videos(user_id);
CREATE INDEX idx_videos_status ON videos(status);
CREATE INDEX idx_videos_created_at ON videos(created_at DESC);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE videos ENABLE ROW LEVEL SECURITY;

-- Create policies
CREATE POLICY "Users can view their own data" ON users
    FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can update their own data" ON users
    FOR UPDATE USING (auth.uid() = id);

CREATE POLICY "Users can view their own videos" ON videos
    FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert their own videos" ON videos
    FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own videos" ON videos
    FOR UPDATE USING (auth.uid() = user_id);
```

6. **Run the application**
```bash
python app.py
```

The application will be available at `http://localhost:5000`

## 📁 Project Structure

```
skyreels-video-platform/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── backend/
│   ├── __init__.py
│   ├── auth.py          # Authentication routes
│   ├── videos.py        # Video generation routes
│   ├── users.py         # User management routes
│   ├── models.py        # Database models
│   └── utils.py         # Utility functions
├── static/
│   ├── css/
│   │   └── style.css    # Main stylesheet
│   └── js/
│       ├── auth.js      # Authentication logic
│       ├── dashboard.js # Dashboard functionality
│       └── generate.js  # Video generation logic
└── templates/
    ├── index.html       # Landing page
    ├── login.html       # Login page
    ├── register.html    # Registration page
    ├── dashboard.html   # User dashboard
    ├── generate.html    # Video generation page
    └── settings.html    # Settings page
```

## 🔧 Configuration

### Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to Settings > API to get your `SUPABASE_URL` and `SUPABASE_KEY`
3. Run the SQL commands from the installation section

### API Configuration

1. Get an API key from [apifree.ai](https://www.apifree.ai/explore)
2. Add it to your `.env` file
3. Users can also add their own API keys in Settings

## 🎥 Video Generation

The platform supports three generation modes:

- **Text-to-Video (T2V)**: Generate videos from text descriptions
- **Image-to-Video (I2V)**: Animate static images
- **Diffusion Forcing**: Generate long-form videos (up to 60 seconds)

### Models Available

- SkyReels-V2-T2V-14B-540P / 720P
- SkyReels-V2-I2V-1.3B/14B-540P / 720P
- SkyReels-V2-DF-1.3B/14B-540P / 720P

## 📊 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get user profile

### Videos
- `POST /api/videos/generate` - Generate new video
- `GET /api/videos` - Get user's videos
- `GET /api/videos/<id>` - Get specific video
- `DELETE /api/videos/<id>` - Delete video

### Users
- `GET /api/users/stats` - Get user statistics
- `PUT /api/users/settings` - Update user settings

## 🚀 Deployment

### Deploy to Render

1. Create a new Web Service on [render.com](https://render.com)
2. Connect your GitHub repository
3. Set environment variables
4. Deploy!

### Deploy to Railway

```bash
railway login
railway init
railway up
```

## 🔒 Security

- JWT tokens for authentication
- Password hashing with bcrypt
- Environment variables for sensitive data
- Row-level security in Supabase
- CORS protection
- Input validation

## 📝 License

MIT License - feel free to use for your projects!

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## 📧 Support

For questions or issues, please open a GitHub issue or contact the maintainer.

---

Built with ❤️ using Flask, Supabase, and SkyReels V2
