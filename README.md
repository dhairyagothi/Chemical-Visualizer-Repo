# 🧪 Chemical Equipment Parameter Visualizer

A **hybrid web + desktop application** for visualizing and analyzing chemical equipment data. This application allows users to upload CSV files containing chemical equipment parameters, perform data analysis, and generate visual reports.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Django](https://img.shields.io/badge/Django-4.2-green.svg)
![React](https://img.shields.io/badge/React-18-blue.svg)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15-purple.svg)

## 📋 Table of Contents

- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Prerequisites](#-prerequisites)
- [Setup Instructions](#-setup-instructions)
  - [Backend Setup](#1-backend-setup-django)
  - [Web Frontend Setup](#2-web-frontend-setup-react)
  - [Desktop Frontend Setup](#3-desktop-frontend-setup-pyqt5)
- [Usage Guide](#-usage-guide)
- [API Documentation](#-api-documentation)
- [Sample Data](#-sample-data)
- [Screenshots](#-screenshots)
- [Demo Video](#-demo-video)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

- **📤 CSV Upload** - Upload CSV files containing equipment data from both web and desktop applications
- **📊 Data Visualization** - Interactive charts (Pie, Bar, Line) using Chart.js (Web) and Matplotlib (Desktop)
- **📈 Analytics** - Automatic calculation of averages, counts, and distributions
- **📋 Data Table** - Sortable, paginated data display with search functionality
- **📥 PDF Reports** - Generate and download professional PDF reports
- **📜 History Management** - Store and access the last 5 uploaded datasets
- **🔐 Authentication** - JWT-based secure authentication system
- **🔄 Real-time Sync** - Both frontends share the same backend API

## 🛠 Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Backend** | Django 4.2 + Django REST Framework | REST API, Authentication, Data Processing |
| **Web Frontend** | React 18 + Vite + Tailwind CSS + Chart.js | Interactive Web Interface |
| **Desktop Frontend** | PyQt5 + Matplotlib | Native Desktop Application |
| **Data Processing** | Pandas | CSV Parsing & Analytics |
| **Database** | SQLite | Data Storage |
| **Authentication** | JWT (Simple JWT) | Secure Token-based Auth |

## 📁 Project Structure

```
Chemical-Visualizer-Repo/
│
├── README.md                    # This file
├── sample_data/
│   └── sample_equipment_data.csv   # Sample CSV for testing
│
├── backend/                     # Django Backend
│   ├── manage.py
│   ├── requirements.txt
│   ├── core/                    # Django Project Settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── api/                     # REST API Application
│       ├── models.py
│       ├── views.py
│       ├── serializers.py
│       ├── urls.py
│       ├── utils.py
│       └── pdf_generator.py
│
├── web-frontend/               # React Web Application
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       ├── components/         # React Components
│       ├── pages/              # Page Views
│       ├── services/           # API Services
│       └── context/            # Auth Context
│
└── desktop-frontend/           # PyQt5 Desktop Application
    ├── requirements.txt
    ├── main.py                 # Entry Point
    ├── api_client.py           # API Communication
    ├── ui_components.py        # UI Widgets
    └── charts.py               # Matplotlib Charts
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.9+** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18+** - [Download Node.js](https://nodejs.org/)
- **Git** - [Download Git](https://git-scm.com/downloads)
- **pip** - Python package manager (included with Python)
- **npm** - Node package manager (included with Node.js)

## 🚀 Setup Instructions

### 1. Backend Setup (Django)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
python manage.py makemigrations api
python manage.py migrate

# Create a superuser (for admin access)
python manage.py createsuperuser

# Start the development server
python manage.py runserver
```

The backend API will be available at: `http://localhost:8000`

### 2. Web Frontend Setup (React)

```bash
# Open a new terminal
# Navigate to web frontend directory
cd web-frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

The web application will be available at: `http://localhost:5173`

### 3. Desktop Frontend Setup (PyQt5)

```bash
# Open a new terminal
# Navigate to desktop frontend directory
cd desktop-frontend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the desktop application
python main.py
```

## 📖 Usage Guide

### Getting Started

1. **Start the Backend Server** (Required first!)
   ```bash
   cd backend
   python manage.py runserver
   ```

2. **Choose your frontend:**
   - **Web**: Open `http://localhost:5173` in your browser
   - **Desktop**: Run `python main.py` in the desktop-frontend folder

3. **Register/Login**
   - Create a new account or use existing credentials
   - The same account works for both web and desktop

4. **Upload CSV Data**
   - Click "Upload CSV" or drag & drop a CSV file
   - Use the provided sample file from `sample_data/sample_equipment_data.csv`

5. **Explore Analytics**
   - View KPI cards with summary statistics
   - Interactive charts showing equipment distribution
   - Sortable data table with all records

6. **Generate Reports**
   - Click "Download Report" to get a PDF summary
   - Reports include all statistics and visualizations

### CSV File Format

Your CSV file should have these columns:

| Column | Type | Description |
|--------|------|-------------|
| Equipment Name | String | Unique identifier for equipment |
| Type | String | Category (Pump, Exchanger, Tank, etc.) |
| Flowrate | Float | Flow rate measurement |
| Pressure | Float | Pressure reading |
| Temperature | Float | Temperature in °C |

## 📡 API Documentation

### Authentication Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register/` | Register new user |
| POST | `/api/auth/login/` | Get JWT tokens |
| POST | `/api/auth/refresh/` | Refresh access token |

### Data Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload/` | Upload CSV file |
| GET | `/api/history/` | Get last 5 uploads |
| GET | `/api/datasets/<id>/` | Get specific dataset |
| DELETE | `/api/datasets/<id>/delete/` | Delete dataset |
| GET | `/api/report/<id>/` | Download PDF report |

### Example API Request

```bash
# Login
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_username", "password": "your_password"}'

# Upload CSV (with token)
curl -X POST http://localhost:8000/api/upload/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@sample_equipment_data.csv"
```

## 📊 Sample Data

The repository includes a sample CSV file at `sample_data/sample_equipment_data.csv` with:

- 20 equipment records
- 6 equipment types (Pump, Exchanger, Tank, Reactor, Compressor, Valve, Separator)
- Realistic parameter values for testing

## 📸 Screenshots

### Web Frontend
- Login Page with gradient background
- Dashboard with KPI cards and charts
- Data table with sorting and pagination
- Upload modal with drag & drop

### Desktop Frontend
- Native PyQt5 window with modern styling
- Matplotlib embedded charts
- History sidebar with quick access
- PDF report generation

## 🎥 Demo Video

A 2-3 minute demo video showcasing:
1. Starting the backend server
2. Logging into both web and desktop apps
3. Uploading a CSV file
4. Viewing analytics and charts
5. Downloading PDF reports
6. Managing upload history

## 🔧 Troubleshooting

### Common Issues

**1. Backend Connection Error**
```
Cannot connect to backend. Make sure Django server is running.
```
**Solution:** Start the Django server first: `python manage.py runserver`

**2. CORS Error (Web)**
```
Access-Control-Allow-Origin error
```
**Solution:** Ensure the web frontend URL is in `CORS_ALLOWED_ORIGINS` in `settings.py`

**3. PyQt5 Display Issues (Desktop)**
```
QApplication was not created in main thread
```
**Solution:** Run the application from the main script: `python main.py`

**4. Missing Dependencies**
```
ModuleNotFoundError: No module named 'xyz'
```
**Solution:** Ensure virtual environment is activated and reinstall requirements

**5. Database Migration Error**
```
No migrations to apply
```
**Solution:** Run:
```bash
python manage.py makemigrations api
python manage.py migrate
```

### Environment Variables

**Web Frontend** (`.env` file):
```
VITE_API_URL=http://localhost:8000/api
```

**Backend** (Optional `.env`):
```
DEBUG=True
SECRET_KEY=your-secret-key
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is created as part of an internship screening task. All rights reserved.

---

## 🙋 Support

If you encounter any issues or have questions:
1. Check the [Troubleshooting](#-troubleshooting) section
2. Review the API documentation
3. Ensure all prerequisites are properly installed

---

**Happy Visualizing! 🧪📊**