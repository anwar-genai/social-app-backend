# Social Media Backend API

A comprehensive, production-ready Django REST API backend for a social media application with advanced features including user management, posts, video uploads, AI-powered content moderation, and auto-caption generation.

## 🚀 Features

### Core Features
- **User Authentication & Authorization**: JWT-based authentication with Djoser
- **User Profiles**: Custom user profiles with avatars, bio, privacy settings, and follow system
- **Posts System**: Text posts with image support, comments, likes, and sharing
- **Video Platform**: Video uploads with metadata extraction, thumbnails, and processing
- **AI Integration**: Content moderation and auto-caption generation using OpenAI APIs
- **Real-time Processing**: Celery-based background task processing
- **API Documentation**: Comprehensive Swagger/OpenAPI documentation

### Technical Features
- **Django REST Framework**: Robust API with serializers, viewsets, and permissions
- **PostgreSQL Database**: Production-ready database with optimized queries
- **Docker Support**: Complete containerization for development and production
- **Redis Caching**: High-performance caching and task queue
- **File Storage**: Configurable local/S3 storage for media files
- **Testing Suite**: Comprehensive pytest-based test coverage
- **CI/CD Pipeline**: GitHub Actions with linting, testing, and deployment
- **Security**: CORS, CSRF protection, and secure authentication

## 🛠️ Tech Stack

- **Backend**: Django 4.2, Django REST Framework 3.14
- **Database**: PostgreSQL 15
- **Cache/Queue**: Redis 7
- **Authentication**: JWT (SimpleJWT) + Djoser
- **Task Queue**: Celery 5.3
- **Documentation**: drf-yasg (Swagger)
- **Testing**: pytest, pytest-django, coverage
- **Containerization**: Docker, Docker Compose
- **AI Services**: OpenAI API integration
- **Media Storage**: Local/S3 configurable

## 📋 Prerequisites

- Docker and Docker Compose
- Python 3.11+ (if running locally)
- PostgreSQL 15+ (if running locally)
- Redis 7+ (if running locally)
- OpenAI API key (for AI features)

## 🚀 Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/social-backend.git
   cd social-backend
   ```

2. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Run database migrations**
   ```bash
   docker-compose exec web python manage.py migrate
   ```

5. **Create a superuser**
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

6. **Access the application**
   - API: http://localhost:8000
   - Admin: http://localhost:8000/admin
   - Swagger Docs: http://localhost:8000/swagger/

### Local Development

1. **Clone and setup**
   ```bash
   git clone https://github.com/yourusername/social-backend.git
   cd social-backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Setup database**
   ```bash
   # Install PostgreSQL and Redis
   # Create database: createdb social_db
   cp env.example .env
   # Edit .env with your database credentials
   ```

3. **Run the application**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

## 📚 API Documentation

### Authentication Endpoints
- `POST /auth/users/` - User registration
- `POST /auth/jwt/create/` - Login (get JWT tokens)
- `POST /auth/jwt/refresh/` - Refresh JWT token
- `POST /auth/users/me/` - Get current user info

### User Management
- `GET /api/users/profile/` - Get/update user profile
- `GET /api/users/search/` - Search users
- `POST /api/users/{user_id}/follow/` - Follow/unfollow user
- `GET /api/users/{user_id}/followers/` - Get followers/following

### Posts
- `GET /api/posts/` - List posts
- `POST /api/posts/` - Create post
- `GET /api/posts/{id}/` - Get post details
- `PUT /api/posts/{id}/` - Update post
- `DELETE /api/posts/{id}/` - Delete post
- `POST /api/posts/{id}/like/` - Like/unlike post
- `GET /api/posts/{id}/comments/` - Get post comments
- `POST /api/posts/{id}/comments/` - Create comment
- `GET /api/posts/feed/` - Get user feed

### Videos
- `GET /api/videos/` - List videos
- `POST /api/videos/` - Upload video
- `GET /api/videos/{id}/` - Get video details
- `POST /api/videos/{id}/like/` - Like/unlike video
- `GET /api/videos/{id}/comments/` - Get video comments
- `POST /api/videos/{id}/comments/` - Create video comment
- `GET /api/videos/feed/` - Get video feed
- `GET /api/videos/trending/` - Get trending videos

### AI Services
- `POST /api/ai/moderate/` - Moderate content
- `POST /api/ai/caption/` - Generate video captions
- `POST /api/ai/analyze/` - Analyze content sentiment
- `GET /api/ai/usage-stats/` - Get AI usage statistics

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Using Docker
docker-compose exec web pytest

# Locally
pytest --cov=apps --cov-report=html
```

Test coverage includes:
- User authentication and profiles
- Post creation, editing, and interactions
- Video upload and processing
- AI service integrations
- API permissions and security

## 🐳 Docker Configuration

### Services
- **web**: Django application server
- **db**: PostgreSQL database
- **redis**: Redis cache and message broker
- **celery**: Background task processor
- **celery-beat**: Periodic task scheduler

### Environment Variables
Key environment variables in `.env`:
```env
SECRET_KEY=your-secret-key
DEBUG=True
DB_HOST=db
DB_USER=postgres
DB_PASSWORD=postgres
CELERY_BROKER_URL=redis://redis:6379/0
OPENAI_API_KEY=your-openai-key
```

## 🔧 Configuration

### Database Settings
The application uses PostgreSQL with optimized settings for production. Connection parameters can be configured via environment variables.

### Media Storage
- **Development**: Local file storage
- **Production**: AWS S3 (configurable via environment variables)

### AI Services
- **Content Moderation**: OpenAI Moderation API
- **Auto Captions**: OpenAI Whisper API
- **Configurable**: Enable/disable via environment variables

## 🚀 Deployment

### Production Deployment
1. Set production environment variables
2. Configure AWS S3 for media storage
3. Set up SSL certificates
4. Configure domain and DNS
5. Deploy using Docker or cloud services

### Environment Variables for Production
```env
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_HOST=your-production-db-host
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_STORAGE_BUCKET_NAME=your-s3-bucket
```

## 📊 Monitoring and Logging

- **Application Logs**: Structured logging with configurable levels
- **Error Tracking**: Sentry integration (optional)
- **Performance Monitoring**: Built-in Django debugging tools
- **Health Checks**: Database and Redis connectivity monitoring

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **CORS Protection**: Configurable cross-origin resource sharing
- **CSRF Protection**: Built-in CSRF token validation
- **Content Moderation**: AI-powered inappropriate content detection
- **Rate Limiting**: API rate limiting (configurable)
- **Input Validation**: Comprehensive input sanitization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 style guidelines
- Write comprehensive tests for new features
- Update documentation for API changes
- Ensure all tests pass before submitting PR

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🎯 Resume Highlights

This project demonstrates expertise in:

- **Full-Stack Development**: Django REST Framework with comprehensive API design
- **Database Design**: Complex relational models with optimized queries
- **DevOps & Deployment**: Docker containerization and CI/CD pipelines
- **AI Integration**: OpenAI API integration for content moderation and processing
- **Testing & Quality**: Comprehensive test coverage with pytest
- **Security**: JWT authentication, CORS, and content moderation
- **Scalability**: Celery background processing and Redis caching
- **Documentation**: API documentation with Swagger/OpenAPI

## 📞 Support

For support, email support@socialmedia.com or create an issue in the GitHub repository.

## 🔗 Links

- [API Documentation](http://localhost:8000/swagger/)
- [Admin Interface](http://localhost:8000/admin/)
- [GitHub Repository](https://github.com/yourusername/social-backend)
- [Issue Tracker](https://github.com/yourusername/social-backend/issues)

---

**Built with ❤️ using Django, PostgreSQL, Redis, and modern DevOps practices.**
