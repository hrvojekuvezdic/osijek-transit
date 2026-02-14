# Osijek Transit - Public Transport System

**Osijek Transit** is a web application for tracking public city transport in real-time. The system enables users to view lines, stations, schedules, live tram tracking and delay reporting. 

**This is a project for Software Engineering course. All data used is fake and/or simulated for the purpose of the project.**

![Django](https://img.shields.io/badge/Django-6%2E0-green)
![Python](https://img.shields.io/badge/Python-3%2E11%2B-blue)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5%2E3-purple)
![WebSockets](https://img.shields.io/badge/WebSockets-Channels-orange)

---

## Table of Contents

- [Features](#features)
- [Technologies](#technologies)
- [Installation](#installation)
- [Running](#running)
- [User Roles](#user-roles)
- [Author](#author)

---

## Features

### Line & Station Management
- View all active tram lines
- Detailed station displays per line
- Search stations
- Display travel direction (outbound/inbound)

### Schedule System
- Dynamic schedules by day type (weekday, Saturday, Sunday)
- Display next 5 arrivals at each station in quick view
- Delay calculation
- Integration with active delays

### Live Tracking
- Real-time tram tracking on map
- Leaflet.js map with markers
- Statistics: active vehicles, average speed, active lines
- WebSocket real-time updates

### Delay System
- Delay reporting by drivers/administrators
- Automatic delay display on schedules
- Group delays by line
- Resolved delay history

### Chat (Reports)
- Real-time chat for communication
- WebSocket-powered messaging
- Role-based badges (Admin, Driver, Passenger)

### Info Panel
- Notices about maintenance, changes, special events
- Different types (Info, Warning, Event, Maintenance)
- Link notices to specific lines
- Time-limited announcements

### Favorite Lines & Stations
- Save favorite lines and stations
- Quick access to favorites
- Personalized profile view

### User System
- Registration and authentication
- Three user roles: Admin, Driver, Passenger
- Personalized profile with favorite lines/stations
- Role-based permissions

---

## Technologies

### Backend
- **Django 6.0.2** - Python web framework
- **Django Channels** - WebSocket support
- **SQLite** - Relational database
- **Redis** - Channel layer for WebSocket
- **WebSocket API** - Real-time communication

### **Frontend**
- **Bootstrap 5.3** - Responsive CSS framework
- **Bootstrap Icons** - Icon library
- **Vanilla JavaScript** - Client-side logic
- **Leaflet.js** - Interactive maps

### **Deployment**
- **Daphne** - ASGI server (for WebSocket)
- **Redis** - Cache and message broker

---

## Installation

### Prerequisites
```bash
Python 3.11+
```

### 1. Clone the repository
```bash
git clone https://gitlab.com/hrvojekuvezdic/osijek-transit.git
cd osijek-transit
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## Running

### 1. Database migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 2. Create superuser
```bash
python manage.py createsuperuser
```

### 3. Start Redis server
```bash
redis-server
```

### 4. Start development server
```bash
# HTTP server (Django)
python manage.py runserver
```

### 5. Access the application
```
HTTP: http://localhost:8000
Admin: http://localhost:8000/admin/
```

### 6. Simulate traffic
```bash
python manage.py simulate_vehicles --speed <speed> --interval 2 --loop
```

For steps 3, 4 and 6 it is suggested to open three separate terminals: one for Redis server, one for development server and one for simulating traffic.

---

## User Roles

### Passenger
- View lines and stations
- Track schedules
- Live tracking
- Save favorite lines/stations
- Access to chat
- View delays

### Driver
- Everything Passanger can do
- Report delays
- Resolve own delays

### Administrator
- Full access to all features
- Add/edit/delete lines and stations
- Manage users
- Create announcements
- Regenerate schedules
- Resolve all delays

---

## Author

- GitLab: [@hrvojekuvezdic](https://gitlab.com/hrvojekuvezdic)
- GitHub: [@hrvojekuvezdic](https://github.com/hrvojekuvezdic)