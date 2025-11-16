# Security Awareness Training Platform

A comprehensive, interactive security awareness training platform built with Django and React. This platform provides organizations with tools to educate employees about cybersecurity through courses, quizzes, phishing simulations, and interactive scenarios.

## Features

### Core Features
- **User Authentication & Authorization** - Secure login with JWT tokens, role-based access control
- **Multi-Organization Support** - Multi-tenant architecture for managing multiple organizations
- **Interactive Training Courses** - Rich course content with lessons, videos, and attachments
- **Quiz System** - Multiple question types (multiple choice, true/false, short answer)
- **Phishing Simulations** - Create and launch phishing campaigns to test user awareness
- **Interactive Scenarios** - Branching decision-tree scenarios for real-world practice
- **Gamification** - Points, levels, badges, streaks, and leaderboards
- **Certificate Generation** - Automatic PDF certificate generation upon course completion
- **Admin Dashboard** - Comprehensive analytics and reporting for administrators
- **Progress Tracking** - Detailed tracking of user progress and performance

### Additional Features
- **Multilingual Support** - English, Spanish, French, German, Chinese, and Arabic
- **Accessibility** - WCAG 2.1 AA compliant with screen reader support
- **Video Integration** - Support for YouTube, Vimeo, and direct video URLs
- **Customizable Content** - Organizations can create custom courses and scenarios
- **Email Notifications** - Automated reminders and notifications
- **Reporting & Analytics** - Detailed reports on training completion, quiz scores, and phishing results

## Tech Stack

### Backend
- **Django 4.2** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL** - Database
- **Redis** - Caching and message broker
- **Celery** - Asynchronous task processing
- **JWT** - Authentication
- **ReportLab** - PDF generation

### Frontend
- **React 18** - UI library
- **React Router** - Routing
- **Zustand** - State management
- **i18next** - Internationalization
- **Axios** - HTTP client
- **Chart.js** - Data visualization

### DevOps
- **Docker & Docker Compose** - Containerization
- **Nginx** - Web server
- **Gunicorn** - WSGI server

## Project Structure

```
Security-Awareness-Training-Platform/
├── backend/
│   ├── config/              # Django settings and configuration
│   ├── accounts/            # User authentication
│   ├── organizations/       # Organization management
│   ├── courses/             # Course and lesson management
│   ├── quizzes/             # Quiz system
│   ├── phishing/            # Phishing simulation
│   ├── scenarios/           # Interactive scenarios
│   ├── gamification/        # Points, badges, leaderboards
│   ├── certificates/        # Certificate generation
│   ├── analytics/           # Reporting and analytics
│   └── manage.py
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/            # API client
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── store/          # State management
│   │   └── i18n.js         # Internationalization
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (for containerized deployment)

### Installation

#### Option 1: Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Security-Awareness-Training-Platform
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Create superuser**
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin

#### Option 2: Local Development

1. **Backend Setup**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt

   # Create .env file with database credentials
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm start
   ```

3. **Run Celery (for background tasks)**
   ```bash
   cd backend
   celery -A config worker -l info
   ```

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Django Settings
DEBUG=True
SECRET_KEY=your-secret-key-here
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=security_training
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432

# Redis
REDIS_URL=redis://localhost:6379/0

# Email Configuration
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@example.com
EMAIL_HOST_PASSWORD=your-password

# Frontend URL
FRONTEND_URL=http://localhost:3000

# Security
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

## Key Features Guide

### For Users
1. **Register/Login** - Create an account or log in
2. **Browse Courses** - View available training courses
3. **Take Quizzes** - Test your knowledge
4. **Play Scenarios** - Practice decision-making in interactive scenarios
5. **Track Progress** - View your points, level, and achievements
6. **Earn Certificates** - Complete courses to earn certificates

### For Administrators
1. **Manage Users** - Add, edit, and manage organization users
2. **Create Content** - Build custom courses, quizzes, and scenarios
3. **Launch Phishing Campaigns** - Test user awareness with simulated phishing emails
4. **View Reports** - Access detailed analytics and compliance reports
5. **Customize Settings** - Configure organization-specific settings

## Accessibility Features

- WCAG 2.1 AA compliant
- Keyboard navigation support
- Screen reader compatible (ARIA labels)
- High contrast mode support
- Reduced motion support
- Skip navigation links
- Semantic HTML

## Multilingual Support

The platform supports the following languages:
- English (en)
- Spanish (es)
- French (fr)
- German (de)
- Chinese (zh)
- Arabic (ar)

Users can change their preferred language in their profile settings.

## Security Features

- JWT-based authentication
- Password validation and hashing
- CSRF protection
- SQL injection prevention
- XSS protection
- Secure HTTP headers
- Role-based access control
- Input sanitization

## Testing

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

### Production Checklist
1. Set `DEBUG=False` in production
2. Use strong `SECRET_KEY`
3. Configure proper `ALLOWED_HOSTS`
4. Set up SSL/TLS certificates
5. Configure production database
6. Set up proper email backend
7. Configure static/media file serving
8. Enable security headers
9. Set up regular backups
10. Configure monitoring and logging

### Docker Production Deployment
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License.

## Support

For support, please open an issue on GitHub or contact your organization's administrator.

## Roadmap

- [ ] Mobile app (iOS/Android)
- [ ] SCORM compliance
- [ ] SSO integration (SAML, OAuth)
- [ ] Advanced reporting with custom dashboards
- [ ] AI-powered content recommendations
- [ ] Automated security awareness campaigns
- [ ] Integration with ticketing systems
- [ ] Blockchain-based certificate verification

## Acknowledgments

- Django and Django REST Framework teams
- React team
- All open-source contributors

---

Built with ❤️ for better cybersecurity awareness
