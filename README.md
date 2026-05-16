# 📚 Registrar Document Request System
## Step-by-Step Implementation Guide (Ubuntu VM)

---

## PART 1 — Install Requirements

```bash
sudo apt update && sudo apt upgrade -y

# Python & pip
sudo apt install python3 python3-pip python3-venv -y

# MySQL Server
sudo apt install mysql-server -y
sudo mysql_secure_installation   # follow prompts, set root password

# Apache + mod_wsgi
sudo apt install apache2 libapache2-mod-wsgi-py3 -y
sudo a2enmod wsgi
```

---

## PART 2 — Set Up MySQL Database

```bash
sudo mysql -u root -p
```

Inside MySQL shell, run:

```sql
source /path/to/schema.sql;
-- or paste the contents of schema.sql manually
exit;
```

Verify it worked:

```bash
mysql -u registrar_user -p registrar_db
SHOW TABLES;   -- should show: document_types, requests, request_items, queue
exit;
```

---

## PART 3 — Deploy the Flask App

```bash
# Copy project files to web directory
sudo cp -r /path/to/registrar_system /var/www/registrar_system

# Install Python dependencies
cd /var/www/registrar_system
sudo pip3 install -r requirements.txt --break-system-packages

# Edit DB credentials in app.py
sudo nano /var/www/registrar_system/app.py
# Change:  "password": "your_password"
# To your actual MySQL registrar_user password
```

---

## PART 4 — Configure Apache

```bash
# Copy the virtual host config
sudo cp /var/www/registrar_system/registrar.conf /etc/apache2/sites-available/

# Enable the site
sudo a2ensite registrar.conf
sudo a2dissite 000-default.conf   # disable default site (optional)

# Restart Apache
sudo systemctl restart apache2
```

Check for errors:

```bash
sudo tail -f /var/log/apache2/registrar_error.log
```

---

## PART 5 — Test the System

Open a browser and go to:

| URL | Purpose |
|-----|---------|
| `http://YOUR_VM_IP/` | Home page |
| `http://YOUR_VM_IP/request` | Student request form |
| `http://YOUR_VM_IP/track` | Track queue status |
| `http://YOUR_VM_IP/dashboard` | Registrar/cashier dashboard |
| `http://YOUR_VM_IP/display` | Queue board (big screen) |

> Replace `YOUR_VM_IP` with your VM's IP address (run `ip a` to find it).

---

## PART 6 — Common Fixes

### Apache shows "403 Forbidden"
```bash
sudo chmod -R 755 /var/www/registrar_system
sudo chown -R www-data:www-data /var/www/registrar_system
```

### MySQL connection refused
```bash
sudo systemctl start mysql
sudo systemctl enable mysql
```

### mod_wsgi not found
```bash
sudo apt install libapache2-mod-wsgi-py3 -y
sudo a2enmod wsgi
sudo systemctl restart apache2
```

### Check Apache status
```bash
sudo systemctl status apache2
```

---

## PART 7 — Workflow Summary

```
Student arrives
    ↓
Opens browser → goes to /request
    ↓
Fills in name, ID, course, documents needed
    ↓
Submits → gets Queue Number (e.g. 007) on screen
    ↓
Waits — watches /display board on waiting area TV
    ↓
Registrar opens /dashboard → sees request details
    ↓
Updates status: Pending → Processing → Ready for Release
    ↓
Queue board shows green "Ready for Release" tile
    ↓
Student claims documents → Registrar marks Released
```

---

## FILE STRUCTURE

```
/var/www/registrar_system/
├── app.py              ← Flask backend (routes, DB logic)
├── wsgi.py             ← Apache WSGI entry point
├── requirements.txt    ← Python packages
├── schema.sql          ← MySQL database setup
├── registrar.conf      ← Apache virtual host config
└── templates/
    ├── base.html       ← Shared layout & nav
    ├── index.html      ← Home page
    ├── request_form.html ← Student form
    ├── confirmation.html ← Queue number receipt
    ├── track.html      ← Status tracker
    ├── dashboard.html  ← Registrar dashboard
    └── display.html    ← Live queue board (TV screen)
```
