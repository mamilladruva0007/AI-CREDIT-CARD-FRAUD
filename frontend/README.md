# AI Credit Card Fraud Detection Platform

An enterprise-grade AI-powered Credit Card Fraud Detection Platform built using FastAPI, Machine Learning, MySQL, HTML, CSS, and JavaScript. The platform enables secure transaction management, fraud detection, dashboard analytics, reports, authentication, and profile management.

---

# Table of Contents

- Overview
- Features
- System Architecture
- Technology Stack
- Project Structure
- Installation
- Backend Setup
- Frontend Setup
- Database Setup
- Machine Learning
- API Endpoints
- Screenshots
- Future Enhancements
- Contributors
- License

---

# Overview

The AI Credit Card Fraud Detection Platform is designed to identify fraudulent credit card transactions using Machine Learning while providing a modern dashboard for monitoring financial activities.

The application includes:

- User Authentication
- Transaction Management
- Fraud Prediction
- Risk Analysis
- Dashboard Analytics
- Reports
- User Profile
- Fraud Alerts
- Real-Time Statistics

---

# Features

## Authentication

- User Registration
- Secure Login
- JWT Authentication
- Password Encryption
- Session Management

## Dashboard

- Total Transactions
- Fraud Transactions
- Safe Transactions
- Prediction Statistics
- Risk Metrics
- Recent Activities

## Transaction Management

- Create Transaction
- View Transactions
- Search Transactions
- Filter Transactions
- Export Data

## AI Prediction

- Fraud Detection
- Fraud Probability
- Risk Score
- Risk Level
- SHAP Explainability
- Random Forest Classification
- Isolation Forest Anomaly Detection

## Reports

- Fraud Summary
- Transaction Analytics
- Charts
- Export Reports

## User Profile

- User Information
- Statistics
- Recent Transactions
- Recent Predictions
- Account Summary

---

# System Architecture

```
                User

                  │

          HTML / CSS / JavaScript

                  │

             REST API

               FastAPI

                  │

     Authentication Service

                  │

      Machine Learning Engine

                  │

             MySQL Database
```

---

# Technology Stack

## Frontend

- HTML5
- CSS3
- JavaScript (ES6)
- Font Awesome

## Backend

- FastAPI
- SQLAlchemy
- Pydantic
- JWT Authentication
- Uvicorn

## Database

- MySQL

## Machine Learning

- Python
- Pandas
- NumPy
- Scikit-Learn
- Random Forest
- Isolation Forest
- SHAP

## Tools

- Git
- GitHub
- Visual Studio Code
- Postman

---

# Project Structure

```
AI-CREDIT-CARD-FRAUD-DETECTION-PLATFORM

│

├── backend
│   ├── app
│   │   ├── core
│   │   ├── database
│   │   ├── models
│   │   ├── routers
│   │   ├── schemas
│   │   ├── services
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── run.py
│
├── frontend
│   ├── assets
│   │   ├── css
│   │   ├── js
│   │   └── images
│   ├── components
│   ├── pages
│   └── index.html
│
├── machine_learning
├── datasets
├── screenshots
└── README.md
```

---

# Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/AI-CREDIT-CARD-FRAUD-DETECTION-PLATFORM.git

cd AI-CREDIT-CARD-FRAUD-DETECTION-PLATFORM
```

---

# Backend Setup

Create a virtual environment.

```bash
python -m venv venv
```

Activate the virtual environment.

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Start the backend server.

```bash
uvicorn app.main:app --reload
```

Backend URL

```
http://127.0.0.1:8000
```

Swagger Documentation

```
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

Run the frontend using Live Server or any local web server.

Open

```
frontend/pages/login.html
```

or

```
frontend/index.html
```

Frontend URL

```
http://127.0.0.1:5500
```

---

# Database Setup

Create a MySQL database.

```sql
CREATE DATABASE fraud_detection;
```

Configure the database connection.

```
DATABASE_URL=mysql+pymysql://username:password@localhost/fraud_detection
```

Run database migrations or create the tables.

---

# Machine Learning

Algorithms Used

- Random Forest Classifier
- Isolation Forest
- Feature Engineering
- SHAP Explainability

Prediction Outputs

- Fraud Detection
- Fraud Probability
- Risk Score
- Risk Level
- Anomaly Score

---

# Authentication

The application uses:

- JWT Access Tokens
- Refresh Tokens
- Password Hashing
- Protected REST APIs

---

# API Endpoints

## Authentication

```
POST   /auth/register
POST   /auth/login
```

## Transactions

```
POST   /transactions
GET    /transactions
GET    /transactions/{id}
PUT    /transactions/{id}
DELETE /transactions/{id}
```

## Predictions

```
POST   /predict
GET    /predictions
```

## Dashboard

```
GET /dashboard
```

## Reports

```
GET /reports
```

## Profile

```
GET /profile
PUT /profile
GET /profile/statistics
GET /profile/recent-transactions
GET /profile/recent-predictions
```

---

# Key Functionalities

- AI-Powered Fraud Detection
- Secure JWT Authentication
- Dashboard Analytics
- Transaction Monitoring
- Fraud Reports
- User Profile Management
- Fraud Alerts
- Responsive User Interface
- RESTful API Architecture

---

# Screenshots

Create a `screenshots` folder and include images such as:

```
dashboard.png
transactions.png
create-transaction.png
predictions.png
reports.png
profile.png
login.png
register.png
```

---

# Future Enhancements

- Email Notifications
- SMS Alerts
- Real-Time Fraud Monitoring
- Kafka Integration
- Redis Caching
- Docker Deployment
- Kubernetes Support
- CI/CD Pipeline
- Multi-Factor Authentication
- Role-Based Access Control
- Cloud Deployment (AWS, Azure, or Google Cloud)

---

# Contributors

**Druva Chandra**

Bachelor of Technology in Computer Science Engineering

AI | Machine Learning | Full Stack Development

GitHub

```
https://github.com/yourusername
```

LinkedIn

```
https://linkedin.com/in/yourprofile
```

---

# License

This project is licensed under the MIT License.

---

# Acknowledgements

This project was developed to demonstrate the practical implementation of Artificial Intelligence and Machine Learning techniques for real-time credit card fraud detection using a modern full-stack architecture.