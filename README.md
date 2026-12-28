# 🌌 Gravity Store eCommerce

[![CI](https://github.com/harshith1432/E-Commerce/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/E-Commerce/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=flat&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14+-336791?style=flat&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A high-performance, premium eCommerce platform built with **Flask**, **PostgreSQL (Neon)**, and **SQLAlchemy**. Designed with a modern UI focusing on glassmorphism and a seamless user experience.

---

## ✨ Key Features

### 🛒 Customer Experience
- **Premium Browsing**: Search, filter by category, and view detailed product specifications.
- **Product Gallery**: High-resolution image galleries and video demonstrations for every product.
- **Smart Cart & Checkout**: Seamless cart management and a secure multi-step checkout process.
- **Order Tracking**: Real-time status updates (Pending → Shipped → Delivered).
- **Personalized Profile**: Manage account details and upload profile avatars.
- **Support System**: Integrated ticketing system for customer inquiries and issue resolution.

### 🔐 Admin Management
- **Dashboard Analytics**: Overview of sales, inventory levels, and order metrics.
- **Robust CRUD**: Advanced product management with support for brands, materials, and model numbers.
- **Inventory Control**: Real-time stock tracking and low-stock alerts.
- **Order Fulfillment**: Efficient workflow for managing and updating order statuses.
- **Ticket Desk**: Manage customer support messages with status tracking (New, Resolved, etc.).

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-Login, Flask-SQLAlchemy
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), JavaScript (ES6+)
- **Database**: PostgreSQL (hosted on Neon)
- **Image Handling**: Pillow (PIL)
- **Environment Management**: Python-dotenv

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10 or higher
- A PostgreSQL database (Neon recommended)

### 2. Installation

Clone the repository:
```bash
git clone https://github.com/yourusername/gravity-store.git
cd gravity-store
```

Create and activate a virtual environment:
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Unix/macOS:
source venv/bin/activate
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Configuration
The project uses environment variables. Create a `.env` file in the root directory (or use the pre-configured one):
```env
DATABASE_URL=postgresql://user:password@hostname/dbname
SECRET_KEY=your_super_secret_key
```

### 4. Initialization
Initialize the database and seed initial data:
```bash
python run.py
```
*(The script will automatically call `db.create_all()` on the first run)*

### 5. Running the App
```bash
python run.py
```
The application will be available at `http://127.0.0.1:5000`

---

## 👥 Test Credentials

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@gravity.store` | `admin123` |
| **Customer** | `user@gravity.store` | `user123` |

---

## 📁 Project Structure

```text
gravity-store/
├── app/
│   ├── routes/          # Blueprint-based routing (Admin, Customer, Auth)
│   ├── templates/       # Jinja2 HTML templates
│   ├── static/          # CSS, JS, and asset files
│   ├── models.py        # Database schema and models
│   └── __init__.py      # App factory and initialization
├── .env                 # Environment configuration
├── config.py            # Flask configuration settings
├── requirements.txt     # Project dependencies
├── run.py               # Entry point
└── LICENSE              # MIT License
```

---

## ⚖️ License

Distributed under the MIT License. See `LICENSE` for more information.

---


