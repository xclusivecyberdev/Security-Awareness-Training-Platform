# Quick Setup Guide

## Quick Start with Docker

1. **Install Docker and Docker Compose**
   - Download from https://www.docker.com/get-started

2. **Clone and Configure**
   ```bash
   git clone <repository-url>
   cd Security-Awareness-Training-Platform
   cp .env.example .env
   ```

3. **Start Services**
   ```bash
   docker-compose up --build
   ```

4. **Create Admin User**
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```

5. **Access Application**
   - Frontend: http://localhost:3000
   - Backend: http://localhost:8000
   - Admin: http://localhost:8000/admin

## Local Development Setup

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install
npm start
```

### Celery Worker
```bash
cd backend
celery -A config worker -l info
```

## Initial Data

To populate the database with sample data:

```bash
cd backend
python manage.py loaddata sample_data.json
```

## Default Credentials

After setup, you can create a test user:
- Email: test@example.com
- Password: TestPass123!

## Troubleshooting

### Port Already in Use
If port 3000 or 8000 is already in use:
```bash
# For frontend
PORT=3001 npm start

# For backend
python manage.py runserver 8001
```

### Database Connection Issues
Make sure PostgreSQL is running:
```bash
# Check status
docker-compose ps

# View logs
docker-compose logs db
```

### Frontend Can't Connect to Backend
Update the API URL in frontend/.env:
```
REACT_APP_API_URL=http://localhost:8000/api
```

## Next Steps

1. Log into the admin panel
2. Create an organization
3. Add users to the organization
4. Create courses and quizzes
5. Launch a phishing campaign
6. View analytics and reports

For detailed documentation, see README.md
