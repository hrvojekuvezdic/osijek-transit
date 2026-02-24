# Osijek Transit - Public Transport System

**Osijek Transit** is a web application for tracking public city transport in real-time. The system enables users to view lines, stations, schedules, live tram tracking, delay reporting, file and view complaints and many other features. 

**This is a project for Software Engineering course. All data used is fake and/or simulated for the purpose of the project.**

Temporary link to video presentation: https://www.youtube.com/watch?v=p1fV1iHZoBA

![Django](https://img.shields.io/badge/Django-6%2E0%2E2-green)
![Python](https://img.shields.io/badge/Python-3%2E12%2B-blue)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5%2E3-purple)
![WebSockets](https://img.shields.io/badge/WebSockets-Daphne-orange)
![Redis](https://img.shields.io/badge/Redis-Server-red)

---

## Table of Contents

- [Installation](#installation)
- [Running](#running)
- [Images](#images)
- [Features](#features)
- [Technologies](#technologies)
- [Role-Based Access Control](#role-based-access-control)
- [Author](#author)

---

## Installation

### Prerequisites
- Python 3.12+
- Redis Server
```bash
sudo apt-get install redis  # Debian
```

### 1. Clone the repository
```bash
git clone https://gitlab.com/hrvojekuvezdic/osijek-transit.git
cd osijek-transit
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

---

## Running

Database (dbsqlite3) is included in the repository for the purposes of the project.

For steps 2 and 4 it is suggested to open two separate terminals: one for development server and one for simulating traffic.

### 1. Start Redis server
```bash
redis-server
```
or to run in background:
```bash
sudo systemctl start redis
```

```bash
redis-cli ping  # should return PONG
```

### 2. Start development server
```bash
python manage.py runserver
```

### 3. Access the application
```
HTTP: http://localhost:8000/
Admin: http://localhost:8000/admin/
```

You can view the application as a guest or register a new account. You can also login to an existing account; three accounts (one for each role) are provided:
```
# admin role
username: admin
password: admin
```

```
# passenger role
username: putnik
password: asdfasdf.1
```

```
# driver role
username: vozac
password: asdfasdf.1
```

All other accounts can be viewed in the admin dashboard. 

All admin accounts' passwords are:
```
admin
```

All non-admin accounts' passwords are:
```
asdfasdf.1
```

### 4. Simulate traffic
City of Osijek does not provide a public API for real-time tram locations. To demonstrate live tracking functionality, a simulation script is included 
that moves vehicles along their OSRM-generated routes and broadcasts position updates via WebSocket.

OSRM (Open Source Routing Machine) is an open-source routing engine that calculates paths along the actual road network.

The script is adjusted to be a Django management command and is ran as follows (speed of 12 to 15 km/h is recommended):
```bash
python manage.py osrm_simulate_vehicles --speed <speed> --interval 2 --loop
```

---

## Images

<img width="1908" height="940" alt="Image" src="https://gitlab.com/-/project/78308694/uploads/5ab5ffae72799e213f17f081e2ef0765/Screenshot_2026-02-19_at_19-28-25_Po%C4%8Detna_-_Osijek_Transit.png" />

<img width="1908" height="940" alt="Image" src="https://gitlab.com/-/project/78308694/uploads/b7ae2664bfc624a86ba7cc49456956a2/Screenshot_2026-02-19_at_19-38-42_1_-_Zeleno_polje_-_Vi%C5%A1njevac_-_Osijek_Transit.png" />

<img width="1908" height="940" alt="Image" src="https://gitlab.com/-/project/78308694/uploads/2bea68d8c852a9cc35ef4f0e9e0ebdff/Screenshot_2026-02-19_at_19-37-10_Live_Tracking_-_Osijek_Transit.png" />


---

## Features

### Line & Station Management
- View all active tram lines
- Detailed station displays per line
- Search stations
- Display travel direction (outbound/inbound)
- Add, edit, delete lines (admin only)
- Add, edit, delete stations (admin only)
- PDF schedule export per station

### Schedule System
- Dynamic schedules by day type (weekday, Saturday, Sunday)
- Display next 5 arrivals at each station in quick view
- Delay calculation applied to real-time arrivals
- Full timetable without delay applied (raw data)
- Regenerate schedules per line/direction/day type (admin only)
- Integration with active delays

### Live Tracking
- Real-time tram tracking on map
- Leaflet.js map with markers
- Statistics: active vehicles, average speed, active lines
- WebSocket real-time updates
- Vehicle list with assigned drivers (admin/driver only)
- Vehicle management: add, delete vehicles (admin only)
- Driver vehicle assignment system

### Delay System
- Delay reporting by drivers/administrators
- Automatic delay display on schedules
- Group delays by line
- Resolved delay history

### Chat
- Real-time public chat for all users
- WebSocket-powered messaging
- Role-based badges (Admin, Driver, Passenger)
- Message history (last hour)

### Complaints
- Passengers can submit complaints
- Admin sees list of open complaints and can take ownership
- Private 1-on-1 chat per complaint via WebSocket
- Complaint status tracking (Open, In Progress, Resolved)
- Complaint history in passenger profile

### Info Panel
- Notices about maintenance, changes, special events
- Different types (Info, Warning, Event, Maintenance)
- Priority levels (Low, Medium, High)
- Link notices to specific lines
- Time-limited announcements
- Detail view per notice

### Favorite Lines & Stations
- Save favorite lines and stations
- Quick access to favorites on home page
- Live delay status shown on favorite lines
- Undo remove favorite action
- Personalized profile view

### User System
- Registration and authentication
- Three user roles: Admin, Driver, Passenger
- Personalized profile with favorite lines, stations and complaint history
- Role-based permissions and access control
- Share station schedule via link or native share (mobile)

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

## Role-Based Access Control

### Passenger
- View lines, stations and schedules
- Live tram tracking
- Save favorite lines and stations
- View delay information
- Access public chat
- View info panel announcements
- Submit and track complaints via private chat
- Share station schedules via link

### Driver
- Report delays
- Resolve own delays
- Assign and release a vehicle
- View vehicle list with assigned drivers

### Administrator
- Add, edit and delete lines and stations
- Add and delete vehicles
- Create and delete info panel announcements
- Regenerate schedules
- Resolve all delays
- View and manage all complaints
- Take ownership of open complaints and respond via private chat

---

## Author

- GitLab: [@hrvojekuvezdic](https://gitlab.com/hrvojekuvezdic)
- GitHub: [@hrvojekuvezdic](https://github.com/hrvojekuvezdic)