# TravelGo – Cloud-Based Travel Booking Platform

**Team Name:** Pathbreakers  
**Project Type:** B.Tech CSE College Project (Full-Stack Web Development + AWS Cloud)

> **Demo Disclaimer:** TravelGo is an educational demonstration project. All routes, schedules, fares, and room inventories are sample data. No real payments are processed. In **Local Mode**, notifications are simulated and written to `data/notifications.log`—no real emails are sent.

---

## 1. Project Introduction

**TravelGo** is a unified, cloud-ready travel booking web application that brings **buses, flights, trains, and hotels** together under one roof. Travellers can register an account, log in securely, search and filter travel options, select bus seats or train classes, make demo bookings, print booking confirmations, and cancel reservations from one dashboard.

The backend is kept cleanly inside a **single `app.py` file** (easy for beginners to read and explain during viva/project demos) and supports two modes:
1. **Local Mode (`STORAGE_MODE=local`, default):** Works immediately on your laptop without any AWS account using persistent JSON files inside `data/`.
2. **AWS Mode (`STORAGE_MODE=aws`):** Connects seamlessly to **Amazon DynamoDB** and **Amazon SNS** using an **EC2 IAM Role / Instance Profile**.

---

## 2. Problem Statement

Travellers typically need to switch between different websites and apps to book buses, trains, flights, and hotels. This creates fragmented booking histories, repeated logins, and an inconsistent user experience. TravelGo solves this by offering a single responsive platform with unified authentication, consistent booking flows, centralized booking management, and cloud-backed storage and notifications.

---

## 3. Objectives

- Provide one platform for **bus, flight, train, and hotel** bookings.
- Implement secure user registration, hashed passwords, protected sessions, CSRF protection, and booking ownership validation.
- Offer distinct, intuitive color-coded themes for each travel mode:
  - **Buses:** Red
  - **Flights:** Blue
  - **Trains:** Green
  - **Hotels:** Purple
- Support persistent local storage for zero-setup development and demonstrations.
- Integrate with **Amazon DynamoDB, Amazon SNS, Amazon EC2, and AWS IAM** with zero hardcoded credentials.

---

## 4. Technologies Used

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask, Werkzeug Security, python-dotenv |
| Frontend | HTML5, CSS3, JavaScript (Vanilla), Bootstrap 5.3, Font Awesome 6.5 |
| Cloud SDK | Boto3 (AWS SDK for Python) |
| Cloud Database | Amazon DynamoDB (`local` fallback: persistent JSON files) |
| Notifications | Amazon SNS (`local` fallback: `data/notifications.log`) |
| Cloud Hosting | Amazon EC2 + Gunicorn |
| Security & Access | AWS IAM Role / Instance Profile (least privilege) |

---

## 5. Features

- **Homepage:** Responsive hero banner, tabbed multi-category search widget with city autocomplete and swap buttons, category overview cards, featured destinations, and cloud architecture overview.
- **User Authentication:** Registration with validation and duplicate-email prevention, secure password hashing (`werkzeug.security`), login/logout with HTTP-only session cookies, and CSRF token validation.
- **Bus Booking (Red Theme):** Route/date/bus-type filtering and an **interactive 24-seat selection map** backed by `/api/booked-seats/<trip_id>`.
- **Flight Booking (Blue Theme):** Departure/arrival search, non-stop vs. 1-stop filters, baggage details, and live seat availability.
- **Train Booking (Green Theme):** Train number/name listings, class selection (`SL`, `3A`, `2A`, `1A`, `CC`, `EC`), and class-wise seat counts and fares.
- **Hotel Booking (Purple Theme):** Destination, check-in/check-out night calculation, Luxury/Budget filters, price/rating sorting, and room availability tracking.
- **Dashboard & My Bookings:** Summary stats, category/status filters, printable confirmation ticket view, and one-click cancellation (restoring inventory automatically).
- **Server-Side Price Calculation:** Fares are always recalculated on the Flask backend before saving a booking.

---

## 6. Project Folder Structure

```text
TravelGo/
├── app.py                     # Complete single-file Flask backend + dual-mode storage layer
├── requirements.txt           # Python dependencies
├── .env.example               # Environment configuration template (copy to .env)
├── .gitignore                 # Excludes .venv, .env, runtime JSON/logs
├── README.md                  # Full documentation & AWS deployment guide
├── data/                      # Persistent local database files (auto-created on run)
│   ├── .gitkeep
│   ├── users.json             # Mirrors TravelGoUsers
│   ├── trips.json             # Mirrors TravelGoTrips
│   ├── hotels.json            # Mirrors TravelGoHotels
│   ├── bookings.json          # Mirrors TravelGoBookings
│   └── notifications.log      # Simulated notification log (local mode only)
├── templates/
│   ├── base.html              # Shared navbar, flash messages, footer
│   ├── index.html             # Homepage & tabbed search widget
│   ├── register.html          # User registration page
│   ├── login.html             # User login page
│   ├── dashboard.html         # Traveller summary dashboard
│   ├── buses.html             # Red-themed bus listings
│   ├── flights.html           # Blue-themed flight listings
│   ├── trains.html            # Green-themed train listings
│   ├── hotels.html            # Purple-themed hotel listings
│   ├── booking.html           # Booking form (with bus seat map) & confirmation ticket
│   └── my_bookings.html       # Booking history, filters & cancellation
└── static/
    ├── css/
    │   └── style.css          # Custom responsive white/blue + category styles
    ├── js/
    │   └── script.js          # Tabs, swap cities, live seat map, fare calculators
    └── images/                # Hero, destination, and hotel images
```

---

## 7. Local Setup & Running Instructions

### Prerequisites
- Python **3.10 – 3.13** is recommended for widest wheel compatibility with packages like `boto3` and `gunicorn`. *(If your machine uses a newer pre-release/bleeding-edge Python such as 3.15, pip may fail to build certain optional packages—check compatibility before installing.)*

### Step 1: Open the project folder
```powershell
cd C:\Users\LENOVO\Desktop\TravelGo
```

### Step 2: Activate the virtual environment
On Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```
*(Or create one first with `python -m venv .venv` if it does not exist.)*

On macOS / Linux / EC2:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies
```powershell
pip install -r requirements.txt
```
*(For local-only testing without AWS or Gunicorn, you only need `Flask` and `python-dotenv`.)*

### Step 4: Configure environment (optional for local mode)
Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```
Keep `STORAGE_MODE=local` in `.env` (this is also the default even if `.env` is omitted).

### Step 5: Run the application
```powershell
python app.py
```
Open your browser and go to: **http://127.0.0.1:5000**

Health check endpoint: **http://127.0.0.1:5000/health**

### How Local Persistence Works
- All registered users, trips, hotels, and bookings are stored as JSON files inside `data/`.
- Sample buses (10), flights (10), trains (10), and hotels (8) are automatically seeded the first time `app.py` runs.
- Stopping and restarting the server **preserves** all users and bookings.
- Booking confirmations and cancellations are appended to `data/notifications.log` with a clear `[LOCAL SIMULATION]` label.

---

## 8. AWS Cloud Architecture

```mermaid
flowchart LR
    U["Traveller Browser"] -->|HTTP/HTTPS| EC2["Amazon EC2\n(Gunicorn + Flask app.py)"]
    EC2 -->|Uses IAM Instance Profile| IAM["AWS IAM Role\n(Least Privilege)"]
    IAM -->|Read/Write| DDB["Amazon DynamoDB\nTravelGoUsers, TravelGoTrips,\nTravelGoHotels, TravelGoBookings"]
    IAM -->|Publish Events| SNS["Amazon SNS\nBookingNotifications Topic"]
    SNS -->|Email / SMS| Sub["Subscribed Inbox / Phone"]
```

---

## 9. AWS Setup Guide

> **Security Rule:** Never hardcode `AWS_ACCESS_KEY_ID` or `AWS_SECRET_ACCESS_KEY` inside `app.py`, `.env`, or Git. On EC2, always use an **IAM Role / Instance Profile**.

### A. Amazon DynamoDB Setup
Create the following **4 tables** in your chosen region (for example, `ap-south-1` Mumbai) using **On-demand** capacity mode:

| Table Name | Partition Key | Type |
| --- | --- | --- |
| `TravelGoUsers` | `email` | String (`S`) |
| `TravelGoTrips` | `trip_id` | String (`S`) |
| `TravelGoHotels` | `hotel_id` | String (`S`) |
| `TravelGoBookings` | `booking_id` | String (`S`) |

### B. Amazon SNS Setup
1. Open **Amazon SNS → Topics → Create topic**.
2. Choose **Standard** and name it `TravelGoBookingNotifications`.
3. Copy the generated **Topic ARN** (e.g., `arn:aws:sns:ap-south-1:123456789012:TravelGoBookingNotifications`).
4. Click **Create subscription**, select **Protocol: Email**, enter your email address, and confirm the subscription link sent to your inbox.

### C. AWS IAM Role Setup (Least Privilege)
1. Open **IAM → Policies → Create policy → JSON**.
2. Paste this policy (replace `REGION` and `ACCOUNT_ID`):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "TravelGoDynamoDBAccess",
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem",
        "dynamodb:Scan",
        "dynamodb:BatchWriteItem"
      ],
      "Resource": [
        "arn:aws:dynamodb:REGION:ACCOUNT_ID:table/TravelGoUsers",
        "arn:aws:dynamodb:REGION:ACCOUNT_ID:table/TravelGoTrips",
        "arn:aws:dynamodb:REGION:ACCOUNT_ID:table/TravelGoHotels",
        "arn:aws:dynamodb:REGION:ACCOUNT_ID:table/TravelGoBookings"
      ]
    },
    {
      "Sid": "TravelGoSNSPublish",
      "Effect": "Allow",
      "Action": "sns:Publish",
      "Resource": "arn:aws:sns:REGION:ACCOUNT_ID:TravelGoBookingNotifications"
    }
  ]
}
```
3. Create an **IAM Role** for **AWS Service → EC2**, attach the policy above, and name it `TravelGoEC2Role`.
4. Attach `TravelGoEC2Role` to your EC2 instance (**Actions → Security → Modify IAM role**).

### D. Amazon EC2 Deployment Steps
1. Launch an **Ubuntu 22.04/24.04 LTS** or **Amazon Linux 2023** `t2.micro` / `t3.micro` instance.
2. Configure the **Security Group** inbound rules:
   - SSH (`22`) – My IP only
   - Custom TCP (`5000`) or HTTP (`80` via Nginx) – Anywhere (`0.0.0.0/0`) for demo access
3. SSH into your EC2 instance and install prerequisites:
```bash
sudo apt update && sudo apt install -y python3-venv python3-pip git
git clone <your-repo-url> TravelGo
cd TravelGo
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
4. Create `.env` on the EC2 server:
```env
FLASK_ENV=production
FLASK_DEBUG=false
SECRET_KEY=<generate-a-long-random-string>
HOST=0.0.0.0
PORT=5000
STORAGE_MODE=aws
AWS_REGION=ap-south-1
DYNAMODB_USERS_TABLE=TravelGoUsers
DYNAMODB_TRIPS_TABLE=TravelGoTrips
DYNAMODB_HOTELS_TABLE=TravelGoHotels
DYNAMODB_BOOKINGS_TABLE=TravelGoBookings
SNS_TOPIC_ARN=arn:aws:sns:ap-south-1:ACCOUNT_ID:TravelGoBookingNotifications
```
5. Seed the DynamoDB tables once with sample buses, flights, trains, and hotels:
```bash
python app.py --seed-aws
```
6. Run TravelGo with Gunicorn:
```bash
gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
```
7. *(Optional)* Run as a background `systemd` service so it stays online after you close SSH:
```ini
# /etc/systemd/system/travelgo.service
[Unit]
Description=TravelGo Flask Web Application
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/TravelGo
EnvironmentFile=/home/ubuntu/TravelGo/.env
ExecStart=/home/ubuntu/TravelGo/.venv/bin/gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
Restart=always

[Install]
WantedBy=multi-user.target
```
Enable and start it:
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now travelgo
sudo systemctl status travelgo
```

> **Note:** AWS deployment has **not** been executed from this local machine—follow the steps above when deploying to your own AWS account.

---

## 10. Verification Checklist

- [ ] Homepage opens cleanly on desktop and mobile
- [ ] Registration validates fields and prevents duplicate emails
- [ ] Login rejects invalid credentials and protects private pages
- [ ] Logout clears session safely
- [ ] Bus search + interactive seat selection + booking works
- [ ] Flight search + non-stop filter + booking works
- [ ] Train search + class selection + booking works
- [ ] Hotel search + Luxury/Budget filters + booking works
- [ ] My Bookings displays accurate statuses and supports cancellation
- [ ] Cancelled bookings free bus seats / restore flight, train, hotel availability
- [ ] Data persists after stopping and restarting `python app.py`

---

## 11. Screenshots

*(Add screenshots of your running project here before submitting your college report.)*

| Page | Screenshot |
| --- | --- |
| Homepage | `docs/screenshots/home.png` |
| Bus Booking & Seat Map | `docs/screenshots/buses.png` |
| Flight Booking | `docs/screenshots/flights.png` |
| Train Booking | `docs/screenshots/trains.png` |
| Hotel Booking | `docs/screenshots/hotels.png` |
| Dashboard & My Bookings | `docs/screenshots/dashboard.png` |

---

## 12. Team Information

- **Project Name:** TravelGo – Cloud-Based Travel Booking Platform
- **Team Name:** Pathbreakers
- **Course:** B.Tech Computer Science & Engineering (CSE)
