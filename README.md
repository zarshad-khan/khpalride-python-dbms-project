<div align="center">

# 🚗 KhpalRide
### Ride-Sharing & Carpool Management System

![Python](https://img.shields.io/badge/Python-3.x-blue?style=flat-square&logo=python)
![MySQL](https://img.shields.io/badge/MySQL-Database-orange?style=flat-square&logo=mysql)
![Status](https://img.shields.io/badge/Status-Completed-success?style=flat-square)
![Type](https://img.shields.io/badge/Semester-Project-purple?style=flat-square)

*A Python + MySQL powered ride-sharing app with GUI — connecting passengers and drivers seamlessly.*

</div>

---

## ✨ Features

| | Feature | Description |
|---|---|---|
| 👤 | User Registration | Register & manage passenger and driver accounts |
| 🚘 | Driver Management | Driver profiles, vehicles & availability tracking |
| 🗺️ | Ride Booking | Book rides with pickup, destination & timing |
| 📍 | Trip Tracking | Real-time ride status from request to completion |
| 🗃️ | Database Backend | Full CRUD operations via optimized MySQL queries |

---

## 🛠️ Tech Stack

```
Frontend  →  Python (Tkinter / PyQt5)
Backend   →  Python
Database  →  MySQL
Bridge    →  mysql-connector-python
```

---

## 🚀 Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/zarshad-khan/khpalride-python-dbms-project.git
cd khpalride-python-dbms-project

# 2. Install dependencies
pip install mysql-connector-python

# 3. Set up the database
mysql -u root -p khpalride < database/khpalride_schema.sql

# 4. Add your credentials in db_connection.py, then run
python main.py
```

---

## 🗄️ Database Tables

`users` · `drivers` · `vehicles` · `rides` · `trips`

> Designed with normalized schema, foreign key constraints, and JOIN-based queries.

---

## 🎓 Semester Project — DBMS

> **Course:** Database Management Systems
> **Concepts:** ER Modeling · Normalization · CRUD · SQL Joins · Python-MySQL Integration

---

<div align="center">

**Made with ❤️ by [Zarshad khan](https://github.com/zarshad-khan)**

</div>