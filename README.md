# 📋 Registrar Document Request System

> A web-based document request and queue management system for university registrar offices, built with Python Flask, MySQL, and Apache on Ubuntu VM.

**Course:** CpEE 401 — Final Project  
**Author:** Beulah C. Tordecilla  
**Institution:** Batangas State University  
**Deployed on:** Ubuntu VM with Apache2 + mod_wsgi

---

## 📌 About the Project

The **Registrar Document Request System** is a full-stack web application that allows students to submit document requests (e.g., Scholarship Applications) online. Registrar staff can manage, track, and update request statuses through a queue-based system.

---

## ✨ Features

- Student document request submission
- Queue management for registrar staff
- Request status tracking (`Pending`, `Ready for Release`, etc.)
- Support for multiple document types
- User authentication system
- Apache-hosted with WSGI deployment
- Access logging via `/var/log/registrar_access.log`

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| Database | MySQL (`registrar_db`) |
| Web Server | Apache2 + mod_wsgi |
| OS | Ubuntu (VM) |
| Config | `registrar.conf`, `wsgi.py` |

---

## 🗂️ Project Structure

```
registrar-system/
├── templates/          # HTML templates
├── app.py              # Main Flask application
├── wsgi.py             # WSGI entry point for Apache
├── registrar.conf      # Apache virtual host config
├── schema.sql          # Database schema
├── requirements.txt    # Python dependencies
├── GUIDE.md            # Full step-by-step setup guide
└── README.md           # This file
```

---

## 🗄️ Database Schema

The `registrar_db` database contains the following tables:

- `users` — system users (staff/admin)
- `requests` — student document requests
- `request_items` — individual items per request
- `document_types` — available document types
- `queue` — processing queue

---

## 🚀 Quick Start

> For full installation instructions, see **[GUIDE.md](GUIDE.md)**

### Prerequisites
- Ubuntu VM
- Python 3, pip, venv
- MySQL Server
- Apache2 + mod_wsgi

### Run Locally (Development)
```bash
cd /var/www/registrar_system
source venv/bin/activate
python3 app.py
```

### Run with Apache (Production)
```bash
sudo systemctl restart apache2
```

---

## 📝 Logging

Application logs are stored at:
```
/var/log/registrar_access.log
```

Apache logs:
```
/var/log/apache2/access.log
/var/log/apache2/error.log
```

---

## 📄 License

This project was created for academic purposes under CpEE 401.
