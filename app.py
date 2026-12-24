"""
TravelGo - Cloud-Based Travel Booking Platform
Team Name: Pathbreakers

Single-file Flask backend supporting two modes:
  1. local (default): Persistent JSON files inside data/ + simulated notifications log.
  2. aws: Amazon DynamoDB (4 tables) + Amazon SNS notifications via IAM Role / boto3.

NOTE: This is a college demonstration project. All bookings are DEMO bookings.
No real payments are processed, and local mode does not send real emails.
"""

from __future__ import annotations

import argparse
import functools
import json
import os
import re
import secrets
import sys
import tempfile
import threading
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

# Load .env variables if python-dotenv is installed (safe fallback if not).
try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# Optional AWS SDK import (only required when STORAGE_MODE=aws).
try:
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError

    BOTO3_AVAILABLE = True
except ImportError:
    boto3 = None  # type: ignore[assignment]
    BotoCoreError = Exception  # type: ignore[assignment,misc]
    ClientError = Exception  # type: ignore[assignment,misc]
    BOTO3_AVAILABLE = False


# =============================================================================
# 1. CONFIGURATION
# =============================================================================

BASE_DIR = Path(__file__).resolve().parent
<<<<<<< HEAD


def _resolve_local_data_dir() -> Path:
    """
    Resolve a writable directory for local JSON storage.
    Uses ./data on local/EC2 runs, and falls back to the OS temp directory (/tmp)
    on serverless platforms like Vercel where the deployment bundle is read-only.
    """
    raw_dir = os.getenv("LOCAL_DATA_DIR", "").strip()
    is_vercel = bool(os.getenv("VERCEL") or os.getenv("VERCEL_ENV"))

    if raw_dir:
        candidate = Path(raw_dir)
        if not candidate.is_absolute():
            candidate = BASE_DIR / candidate
    elif is_vercel:
        candidate = Path(tempfile.gettempdir()) / "travelgo_data"
    else:
        candidate = BASE_DIR / "data"

    try:
        candidate.mkdir(parents=True, exist_ok=True)
        probe = candidate / ".write_probe"
        probe.touch()
        probe.unlink(missing_ok=True)
        return candidate
    except OSError:
        fallback = Path(tempfile.gettempdir()) / "travelgo_data"
        fallback.mkdir(parents=True, exist_ok=True)
        return fallback


LOCAL_DATA_DIR = _resolve_local_data_dir()
=======
LOCAL_DATA_DIR = Path(os.getenv("LOCAL_DATA_DIR", BASE_DIR / "data"))
if not LOCAL_DATA_DIR.is_absolute():
    LOCAL_DATA_DIR = BASE_DIR / LOCAL_DATA_DIR
>>>>>>> 3746ac7d1ef77ff8f050267c268e0d0dd00aadca

STORAGE_MODE = os.getenv("STORAGE_MODE", "local").strip().lower()
if STORAGE_MODE not in {"local", "aws"}:
    STORAGE_MODE = "local"

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1").strip()
DYNAMODB_USERS_TABLE = os.getenv("DYNAMODB_USERS_TABLE", "TravelGoUsers").strip()
DYNAMODB_TRIPS_TABLE = os.getenv("DYNAMODB_TRIPS_TABLE", "TravelGoTrips").strip()
DYNAMODB_HOTELS_TABLE = os.getenv("DYNAMODB_HOTELS_TABLE", "TravelGoHotels").strip()
DYNAMODB_BOOKINGS_TABLE = os.getenv("DYNAMODB_BOOKINGS_TABLE", "TravelGoBookings").strip()
SNS_TOPIC_ARN = os.getenv("SNS_TOPIC_ARN", "").strip()


def _load_or_create_secret_key() -> str:
<<<<<<< HEAD
    """Use SECRET_KEY from environment, or persist a random local key when writable."""
=======
    """Use SECRET_KEY from environment, or persist a random local key for dev restarts."""
>>>>>>> 3746ac7d1ef77ff8f050267c268e0d0dd00aadca
    env_key = os.getenv("SECRET_KEY", "").strip()
    if env_key and env_key != "replace-this-with-a-long-random-secret-key":
        return env_key

<<<<<<< HEAD
    key_file = LOCAL_DATA_DIR / ".secret_key"
    try:
        if key_file.exists():
            saved_key = key_file.read_text(encoding="utf-8").strip()
            if saved_key:
                return saved_key
    except OSError:
        pass

    generated = secrets.token_hex(32)
    try:
        LOCAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
        key_file.write_text(generated, encoding="utf-8")
    except OSError:
        pass
=======
    LOCAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
    key_file = LOCAL_DATA_DIR / ".secret_key"
    if key_file.exists():
        saved_key = key_file.read_text(encoding="utf-8").strip()
        if saved_key:
            return saved_key

    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
>>>>>>> 3746ac7d1ef77ff8f050267c268e0d0dd00aadca
    return generated


app = Flask(__name__)
app.config["SECRET_KEY"] = _load_or_create_secret_key()
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv("SESSION_COOKIE_SECURE", "false").strip().lower() == "true"
)
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=12)

TEAM_NAME = "Pathbreakers"
APP_NAME = "TravelGo"

CATEGORY_META = {
    "bus": {"label": "Buses", "plural": "Buses", "color": "bus", "icon": "fa-bus", "route": "buses"},
    "flight": {"label": "Flights", "plural": "Flights", "color": "flight", "icon": "fa-plane", "route": "flights"},
    "train": {"label": "Trains", "plural": "Trains", "color": "train", "icon": "fa-train", "route": "trains"},
    "hotel": {"label": "Hotels", "plural": "Hotels", "color": "hotel", "icon": "fa-hotel", "route": "hotels"},
}

FEATURED_DESTINATIONS = [
    {
        "city": "Goa",
        "tagline": "Sun-kissed beaches, coastal cafes & relaxing retreats",
        "starting_price": 1299,
        "image": "images/dest-goa.jpg",
        "badge": "Top Beach Escape",
    },
    {
        "city": "Jaipur",
        "tagline": "Royal palaces, vibrant bazaars & heritage stays",
        "starting_price": 799,
        "image": "images/dest-jaipur.jpg",
        "badge": "Heritage Favorite",
    },
    {
        "city": "Manali",
        "tagline": "Snow-capped peaks, pine valleys & mountain drives",
        "starting_price": 1350,
        "image": "images/dest-manali.jpg",
        "badge": "Hill Station",
    },
    {
        "city": "Kochi",
        "tagline": "Serene Kerala backwaters, houseboats & lush lagoons",
        "starting_price": 1150,
        "image": "images/dest-kerala.jpg",
        "badge": "Nature Retreat",
    },
]

# Bus seat layout: 6 rows x 4 seats (24 seats total)
BUS_SEAT_ROWS = [
    ["A1", "A2", "A3", "A4"],
    ["B1", "B2", "B3", "B4"],
    ["C1", "C2", "C3", "C4"],
    ["D1", "D2", "D3", "D4"],
    ["E1", "E2", "E3", "E4"],
    ["F1", "F2", "F3", "F4"],
]
ALL_BUS_SEATS = [seat for row in BUS_SEAT_ROWS for seat in row]


# =============================================================================
# 2. REALISTIC SAMPLE DATA (USED FOR LOCAL SEEDING & OPTIONAL AWS SEEDING)
# =============================================================================

SAMPLE_TRIPS: list[dict[str, Any]] = [
    # ---------- BUSES ----------
    {
        "trip_id": "BUS-101",
        "category": "bus",
        "operator": "IntrCity SmartBus",
        "service_name": "Volvo Multi-Axle AC Sleeper",
        "origin": "Delhi",
        "destination": "Jaipur",
        "departure_time": "06:30",
        "arrival_time": "12:00",
        "duration": "5h 30m",
        "base_price": 799,
        "bus_type": "AC Sleeper",
        "amenities": ["Wi-Fi", "Charging Point", "Water Bottle", "GPS Tracking"],
        "total_seats": 24,
        "prebooked_seats": ["A1", "B2", "C3", "D4"],
        "rating": 4.6,
    },
    {
        "trip_id": "BUS-102",
        "category": "bus",
        "operator": "Zingbus",
        "service_name": "Bharat Benz AC Seater",
        "origin": "Delhi",
        "destination": "Jaipur",
        "departure_time": "14:00",
        "arrival_time": "19:15",
        "duration": "5h 15m",
        "base_price": 649,
        "bus_type": "AC Semi-Sleeper",
        "amenities": ["Charging Point", "Reading Light", "Blanket"],
        "total_seats": 24,
        "prebooked_seats": ["A2", "A3", "E1"],
        "rating": 4.4,
    },
    {
        "trip_id": "BUS-103",
        "category": "bus",
        "operator": "Himachal Volvo Express",
        "service_name": "Scania Luxury Hill Cruiser",
        "origin": "Delhi",
        "destination": "Manali",
        "departure_time": "19:30",
        "arrival_time": "08:30",
        "duration": "13h 00m",
        "base_price": 1350,
        "bus_type": "AC Semi-Sleeper",
        "amenities": ["Blanket", "Charging Point", "Water Bottle", "Recliner Seats"],
        "total_seats": 24,
        "prebooked_seats": ["A1", "A2", "B1", "C4", "F2"],
        "rating": 4.7,
    },
    {
        "trip_id": "BUS-104",
        "category": "bus",
        "operator": "Neeta Volvo",
        "service_name": "Expressway AC Coach",
        "origin": "Mumbai",
        "destination": "Pune",
        "departure_time": "07:00",
        "arrival_time": "10:30",
        "duration": "3h 30m",
        "base_price": 499,
        "bus_type": "AC Seater",
        "amenities": ["Charging Point", "Wi-Fi", "Live Tracking"],
        "total_seats": 24,
        "prebooked_seats": ["B3", "B4", "D1"],
        "rating": 4.5,
    },
    {
        "trip_id": "BUS-105",
        "category": "bus",
        "operator": "VRL Travels",
        "service_name": "Coastal AC Sleeper",
        "origin": "Mumbai",
        "destination": "Goa",
        "departure_time": "20:00",
        "arrival_time": "08:00",
        "duration": "12h 00m",
        "base_price": 1299,
        "bus_type": "AC Sleeper",
        "amenities": ["Blanket", "Pillow", "Charging Point", "Water Bottle"],
        "total_seats": 24,
        "prebooked_seats": ["A4", "C1", "C2", "E4"],
        "rating": 4.6,
    },
    {
        "trip_id": "BUS-106",
        "category": "bus",
        "operator": "Orange Travels",
        "service_name": "Deccan Premium Sleeper",
        "origin": "Bengaluru",
        "destination": "Hyderabad",
        "departure_time": "21:15",
        "arrival_time": "06:30",
        "duration": "9h 15m",
        "base_price": 1099,
        "bus_type": "AC Sleeper",
        "amenities": ["Wi-Fi", "Blanket", "Snacks", "Charging Point"],
        "total_seats": 24,
        "prebooked_seats": ["B1", "B2", "D2", "E3"],
        "rating": 4.8,
    },
    {
        "trip_id": "BUS-107",
        "category": "bus",
        "operator": "SRS Travels",
        "service_name": "Southern Star Multi-Axle",
        "origin": "Bengaluru",
        "destination": "Goa",
        "departure_time": "20:30",
        "arrival_time": "07:45",
        "duration": "11h 15m",
        "base_price": 1249,
        "bus_type": "AC Sleeper",
        "amenities": ["Charging Point", "Blanket", "GPS Tracking"],
        "total_seats": 24,
        "prebooked_seats": ["A1", "D3", "F1"],
        "rating": 4.3,
    },
    {
        "trip_id": "BUS-108",
        "category": "bus",
        "operator": "KSRTC Airavat",
        "service_name": "Club Class AC Coach",
        "origin": "Bengaluru",
        "destination": "Kochi",
        "departure_time": "21:00",
        "arrival_time": "07:30",
        "duration": "10h 30m",
        "base_price": 1150,
        "bus_type": "AC Semi-Sleeper",
        "amenities": ["Water Bottle", "Blanket", "Recliner Seats"],
        "total_seats": 24,
        "prebooked_seats": ["C2", "C3", "E2"],
        "rating": 4.5,
    },
    {
        "trip_id": "BUS-109",
        "category": "bus",
        "operator": "IntrCity SmartBus",
        "service_name": "Highway Lounge Seater",
        "origin": "Chennai",
        "destination": "Bengaluru",
        "departure_time": "06:00",
        "arrival_time": "12:15",
        "duration": "6h 15m",
        "base_price": 749,
        "bus_type": "AC Seater",
        "amenities": ["Wi-Fi", "Charging Point", "Water Bottle"],
        "total_seats": 24,
        "prebooked_seats": ["A3", "B4", "F4"],
        "rating": 4.4,
    },
    {
        "trip_id": "BUS-110",
        "category": "bus",
        "operator": "Zingbus",
        "service_name": "Pink City Night Express",
        "origin": "Jaipur",
        "destination": "Delhi",
        "departure_time": "22:00",
        "arrival_time": "03:30",
        "duration": "5h 30m",
        "base_price": 729,
        "bus_type": "AC Sleeper",
        "amenities": ["Blanket", "Charging Point", "GPS Tracking"],
        "total_seats": 24,
        "prebooked_seats": ["A2", "D1", "E1"],
        "rating": 4.5,
    },

    # ---------- FLIGHTS ----------
    {
        "trip_id": "FLT-201",
        "category": "flight",
        "operator": "IndiGo",
        "service_name": "6E-2145",
        "origin": "Delhi",
        "destination": "Mumbai",
        "departure_time": "07:15",
        "arrival_time": "09:30",
        "duration": "2h 15m",
        "stops": "Non-stop",
        "base_price": 4650,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 34,
        "rating": 4.5,
    },
    {
        "trip_id": "FLT-202",
        "category": "flight",
        "operator": "Air India",
        "service_name": "AI-805",
        "origin": "Delhi",
        "destination": "Mumbai",
        "departure_time": "17:40",
        "arrival_time": "20:00",
        "duration": "2h 20m",
        "stops": "Non-stop",
        "base_price": 5290,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin + Meal",
        "seats_available": 22,
        "rating": 4.6,
    },
    {
        "trip_id": "FLT-203",
        "category": "flight",
        "operator": "Akasa Air",
        "service_name": "QP-1308",
        "origin": "Delhi",
        "destination": "Goa",
        "departure_time": "10:20",
        "arrival_time": "12:55",
        "duration": "2h 35m",
        "stops": "Non-stop",
        "base_price": 5499,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 28,
        "rating": 4.4,
    },
    {
        "trip_id": "FLT-204",
        "category": "flight",
        "operator": "IndiGo",
        "service_name": "6E-6412",
        "origin": "Mumbai",
        "destination": "Bengaluru",
        "departure_time": "08:45",
        "arrival_time": "10:30",
        "duration": "1h 45m",
        "stops": "Non-stop",
        "base_price": 3890,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 40,
        "rating": 4.5,
    },
    {
        "trip_id": "FLT-205",
        "category": "flight",
        "operator": "Air India Express",
        "service_name": "IX-1182",
        "origin": "Bengaluru",
        "destination": "Kochi",
        "departure_time": "13:10",
        "arrival_time": "14:25",
        "duration": "1h 15m",
        "stops": "Non-stop",
        "base_price": 2799,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 19,
        "rating": 4.3,
    },
    {
        "trip_id": "FLT-206",
        "category": "flight",
        "operator": "SpiceJet",
        "service_name": "SG-412",
        "origin": "Delhi",
        "destination": "Jaipur",
        "departure_time": "06:10",
        "arrival_time": "07:10",
        "duration": "1h 00m",
        "stops": "Non-stop",
        "base_price": 2499,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 16,
        "rating": 4.1,
    },
    {
        "trip_id": "FLT-207",
        "category": "flight",
        "operator": "Air India",
        "service_name": "AI-542",
        "origin": "Hyderabad",
        "destination": "Delhi",
        "departure_time": "15:25",
        "arrival_time": "17:50",
        "duration": "2h 25m",
        "stops": "Non-stop",
        "base_price": 4950,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin + Meal",
        "seats_available": 25,
        "rating": 4.5,
    },
    {
        "trip_id": "FLT-208",
        "category": "flight",
        "operator": "IndiGo",
        "service_name": "6E-781",
        "origin": "Chennai",
        "destination": "Kolkata",
        "departure_time": "11:00",
        "arrival_time": "13:20",
        "duration": "2h 20m",
        "stops": "Non-stop",
        "base_price": 4399,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 31,
        "rating": 4.4,
    },
    {
        "trip_id": "FLT-209",
        "category": "flight",
        "operator": "Akasa Air",
        "service_name": "QP-1519",
        "origin": "Mumbai",
        "destination": "Goa",
        "departure_time": "14:40",
        "arrival_time": "15:55",
        "duration": "1h 15m",
        "stops": "Non-stop",
        "base_price": 3199,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 27,
        "rating": 4.6,
    },
    {
        "trip_id": "FLT-210",
        "category": "flight",
        "operator": "Air India",
        "service_name": "AI-672",
        "origin": "Bengaluru",
        "destination": "Jaipur",
        "departure_time": "09:15",
        "arrival_time": "13:10",
        "duration": "3h 55m",
        "stops": "1 Stop (Mumbai)",
        "base_price": 5890,
        "cabin_class": "Economy",
        "baggage": "15 kg check-in + 7 kg cabin",
        "seats_available": 14,
        "rating": 4.2,
    },

    # ---------- TRAINS ----------
    {
        "trip_id": "TRN-301",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12952",
        "service_name": "Mumbai Rajdhani Express",
        "origin": "Delhi",
        "destination": "Mumbai",
        "departure_time": "16:55",
        "arrival_time": "08:35",
        "duration": "15h 40m",
        "base_price": 2150,
        "classes": {
            "3A": {"label": "AC 3-Tier (3A)", "price": 2150, "available": 42},
            "2A": {"label": "AC 2-Tier (2A)", "price": 3080, "available": 18},
            "1A": {"label": "AC First Class (1A)", "price": 5190, "available": 8},
        },
        "rating": 4.8,
    },
    {
        "trip_id": "TRN-302",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12015",
        "service_name": "Ajmer Shatabdi Express",
        "origin": "Delhi",
        "destination": "Jaipur",
        "departure_time": "06:10",
        "arrival_time": "10:40",
        "duration": "4h 30m",
        "base_price": 865,
        "classes": {
            "CC": {"label": "AC Chair Car (CC)", "price": 865, "available": 55},
            "EC": {"label": "Executive Chair Car (EC)", "price": 1620, "available": 14},
        },
        "rating": 4.7,
    },
    {
        "trip_id": "TRN-303",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "22221",
        "service_name": "CSMT Vande Bharat Express",
        "origin": "Mumbai",
        "destination": "Pune",
        "departure_time": "07:05",
        "arrival_time": "10:15",
        "duration": "3h 10m",
        "base_price": 760,
        "classes": {
            "CC": {"label": "AC Chair Car (CC)", "price": 760, "available": 48},
            "EC": {"label": "Executive Chair Car (EC)", "price": 1420, "available": 12},
        },
        "rating": 4.9,
    },
    {
        "trip_id": "TRN-304",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "22229",
        "service_name": "Madgaon Vande Bharat Express",
        "origin": "Mumbai",
        "destination": "Goa",
        "departure_time": "05:25",
        "arrival_time": "13:10",
        "duration": "7h 45m",
        "base_price": 1495,
        "classes": {
            "CC": {"label": "AC Chair Car (CC)", "price": 1495, "available": 36},
            "EC": {"label": "Executive Chair Car (EC)", "price": 2740, "available": 10},
        },
        "rating": 4.8,
    },
    {
        "trip_id": "TRN-305",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12786",
        "service_name": "Kacheguda SF Express",
        "origin": "Bengaluru",
        "destination": "Hyderabad",
        "departure_time": "18:20",
        "arrival_time": "05:30",
        "duration": "11h 10m",
        "base_price": 385,
        "classes": {
            "SL": {"label": "Sleeper Class (SL)", "price": 385, "available": 74},
            "3A": {"label": "AC 3-Tier (3A)", "price": 1020, "available": 28},
            "2A": {"label": "AC 2-Tier (2A)", "price": 1460, "available": 16},
        },
        "rating": 4.4,
    },
    {
        "trip_id": "TRN-306",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12627",
        "service_name": "Karnataka Express",
        "origin": "Bengaluru",
        "destination": "Delhi",
        "departure_time": "19:20",
        "arrival_time": "09:00",
        "duration": "37h 40m",
        "base_price": 845,
        "classes": {
            "SL": {"label": "Sleeper Class (SL)", "price": 845, "available": 60},
            "3A": {"label": "AC 3-Tier (3A)", "price": 2240, "available": 22},
            "2A": {"label": "AC 2-Tier (2A)", "price": 3210, "available": 11},
        },
        "rating": 4.5,
    },
    {
        "trip_id": "TRN-307",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12695",
        "service_name": "Thiruvananthapuram Mail",
        "origin": "Chennai",
        "destination": "Kochi",
        "departure_time": "15:20",
        "arrival_time": "02:55",
        "duration": "11h 35m",
        "base_price": 415,
        "classes": {
            "SL": {"label": "Sleeper Class (SL)", "price": 415, "available": 68},
            "3A": {"label": "AC 3-Tier (3A)", "price": 1110, "available": 25},
            "2A": {"label": "AC 2-Tier (2A)", "price": 1590, "available": 14},
        },
        "rating": 4.4,
    },
    {
        "trip_id": "TRN-308",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12840",
        "service_name": "Howrah Mail",
        "origin": "Chennai",
        "destination": "Kolkata",
        "departure_time": "19:00",
        "arrival_time": "22:50",
        "duration": "27h 50m",
        "base_price": 690,
        "classes": {
            "SL": {"label": "Sleeper Class (SL)", "price": 690, "available": 52},
            "3A": {"label": "AC 3-Tier (3A)", "price": 1820, "available": 20},
            "2A": {"label": "AC 2-Tier (2A)", "price": 2610, "available": 9},
        },
        "rating": 4.3,
    },
    {
        "trip_id": "TRN-309",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "12414",
        "service_name": "Pooja SF Express",
        "origin": "Jaipur",
        "destination": "Delhi",
        "departure_time": "16:10",
        "arrival_time": "21:20",
        "duration": "5h 10m",
        "base_price": 265,
        "classes": {
            "SL": {"label": "Sleeper Class (SL)", "price": 265, "available": 80},
            "3A": {"label": "AC 3-Tier (3A)", "price": 695, "available": 30},
            "2A": {"label": "AC 2-Tier (2A)", "price": 995, "available": 12},
        },
        "rating": 4.3,
    },
    {
        "trip_id": "TRN-310",
        "category": "train",
        "operator": "Indian Railways",
        "train_number": "22436",
        "service_name": "Varanasi Vande Bharat",
        "origin": "Delhi",
        "destination": "Varanasi",
        "departure_time": "06:00",
        "arrival_time": "14:00",
        "duration": "8h 00m",
        "base_price": 1750,
        "classes": {
            "CC": {"label": "AC Chair Car (CC)", "price": 1750, "available": 44},
            "EC": {"label": "Executive Chair Car (EC)", "price": 3290, "available": 10},
        },
        "rating": 4.9,
    },
]

SAMPLE_HOTELS: list[dict[str, Any]] = [
    {
        "hotel_id": "HTL-401",
        "name": "Azure Tide Beach Resort",
        "city": "Goa",
        "location": "Calangute Beach Road, North Goa",
        "tier": "Luxury",
        "price_per_night": 6800,
        "rooms_available": 12,
        "total_rooms": 18,
        "rating": 4.8,
        "amenities": ["Infinity Pool", "Beach Access", "Free Breakfast", "Spa", "Wi-Fi"],
        "description": "Upscale sea-facing resort with sunset infinity pool, airy suites, and direct beach access.",
        "image": "images/hotel-luxury.jpg",
    },
    {
        "hotel_id": "HTL-402",
        "name": "Palm Breeze Budget Inn",
        "city": "Goa",
        "location": "Baga Lane, North Goa",
        "tier": "Budget",
        "price_per_night": 1850,
        "rooms_available": 15,
        "total_rooms": 20,
        "rating": 4.3,
        "amenities": ["Free Wi-Fi", "AC Rooms", "24x7 Front Desk", "Parking"],
        "description": "Clean, bright, pocket-friendly stay just a short walk from Baga Beach and local cafes.",
        "image": "images/hotel-budget.jpg",
    },
    {
        "hotel_id": "HTL-403",
        "name": "Rajputana Heritage Haveli",
        "city": "Jaipur",
        "location": "Bani Park, Near Hawa Mahal",
        "tier": "Luxury",
        "price_per_night": 5400,
        "rooms_available": 8,
        "total_rooms": 12,
        "rating": 4.7,
        "amenities": ["Rooftop Dining", "Pool", "Free Breakfast", "Wi-Fi", "Airport Shuttle"],
        "description": "Restored sandstone heritage stay blending royal Rajasthani architecture with modern comforts.",
        "image": "images/dest-jaipur.jpg",
    },
    {
        "hotel_id": "HTL-404",
        "name": "Pink City Comfort Stay",
        "city": "Jaipur",
        "location": "MI Road, Central Jaipur",
        "tier": "Budget",
        "price_per_night": 1499,
        "rooms_available": 18,
        "total_rooms": 24,
        "rating": 4.2,
        "amenities": ["Free Wi-Fi", "AC Rooms", "Workspace", "Housekeeping"],
        "description": "Well-connected city hotel ideal for students, families, and weekend sightseeing trips.",
        "image": "images/hotel-budget.jpg",
    },
    {
        "hotel_id": "HTL-405",
        "name": "Pinecrest Himalayan Retreat",
        "city": "Manali",
        "location": "Old Manali Valley Road",
        "tier": "Luxury",
        "price_per_night": 5900,
        "rooms_available": 9,
        "total_rooms": 14,
        "rating": 4.8,
        "amenities": ["Mountain View", "Heated Rooms", "Breakfast", "Bonfire", "Wi-Fi"],
        "description": "Cozy timber-and-glass mountain retreat overlooking snow-covered peaks and cedar forests.",
        "image": "images/dest-manali.jpg",
    },
    {
        "hotel_id": "HTL-406",
        "name": "Lagoon Horizon Resort",
        "city": "Kochi",
        "location": "Fort Kochi Backwaters",
        "tier": "Luxury",
        "price_per_night": 6200,
        "rooms_available": 10,
        "total_rooms": 15,
        "rating": 4.7,
        "amenities": ["Backwater View", "Pool", "Ayurveda Spa", "Breakfast", "Wi-Fi"],
        "description": "Tranquil waterfront getaway with curated houseboat tours and authentic Kerala cuisine.",
        "image": "images/dest-kerala.jpg",
    },
    {
        "hotel_id": "HTL-407",
        "name": "Marine Crest Grand Hotel",
        "city": "Mumbai",
        "location": "Bandra West, Mumbai",
        "tier": "Luxury",
        "price_per_night": 7900,
        "rooms_available": 11,
        "total_rooms": 20,
        "rating": 4.9,
        "amenities": ["Rooftop Pool", "Gym", "Fine Dining", "Wi-Fi", "Valet Parking"],
        "description": "Contemporary skyline hotel with executive lounges and quick access to business districts.",
        "image": "images/hotel-luxury.jpg",
    },
    {
        "hotel_id": "HTL-408",
        "name": "TechPark Express Stay",
        "city": "Bengaluru",
        "location": "Indiranagar 100 Feet Road",
        "tier": "Budget",
        "price_per_night": 2199,
        "rooms_available": 14,
        "total_rooms": 22,
        "rating": 4.4,
        "amenities": ["High-Speed Wi-Fi", "AC Rooms", "Work Desk", "Breakfast Option"],
        "description": "Minimalist, spotless boutique stay close to metro stations, cafes, and tech hubs.",
        "image": "images/hotel-budget.jpg",
    },
]


# =============================================================================
# 3. HELPER FUNCTIONS (JSON <-> DYNAMODB DECIMAL, VALIDATION, IDS)
# =============================================================================

def _to_dynamodb_item(value: Any) -> Any:
    """Recursively convert floats to Decimal because DynamoDB rejects raw floats."""
    if isinstance(value, float):
        return Decimal(str(value))
    if isinstance(value, list):
        return [_to_dynamodb_item(v) for v in value]
    if isinstance(value, dict):
        return {k: _to_dynamodb_item(v) for k, v in value.items()}
    return value


def _from_dynamodb_item(value: Any) -> Any:
    """Recursively convert DynamoDB Decimal values back to int/float for Python & JSON."""
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    if isinstance(value, list):
        return [_from_dynamodb_item(v) for v in value]
    if isinstance(value, dict):
        return {k: _from_dynamodb_item(v) for k, v in value.items()}
    return value


def _normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def _is_valid_email(email: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email))


def _normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    return digits


def _is_valid_phone(phone: str) -> bool:
    digits = _normalize_phone(phone)
    return len(digits) == 10 and digits[0] in "6789012345"


def _parse_iso_date(date_str: str) -> date | None:
    try:
        return datetime.strptime((date_str or "").strip(), "%Y-%m-%d").date()
    except ValueError:
        return None


def _generate_booking_id(category: str) -> str:
    code = category[:3].upper()
    stamp = datetime.now().strftime("%Y%m%d")
    suffix = secrets.token_hex(3).upper()
    return f"TG-{code}-{stamp}-{suffix}"


def _default_travel_date(days_ahead: int = 1) -> str:
    return (date.today() + timedelta(days=days_ahead)).isoformat()


def _safe_next_url(target: str | None) -> str:
    """Allow only local relative redirects to prevent open-redirect attacks."""
    if target and target.startswith("/") and not target.startswith("//"):
        return target
    return url_for("dashboard")


def _extract_unique_cities(items: list[dict[str, Any]], keys: tuple[str, ...]) -> list[str]:
    cities: set[str] = set()
    for item in items:
        for key in keys:
            val = item.get(key)
            if val:
                cities.add(str(val))
    return sorted(cities)


# =============================================================================
# 4. STORAGE & NOTIFICATION LAYER (DUAL MODE: LOCAL JSON OR AWS)
# =============================================================================

class TravelGoStore:
    """
    Unified data layer mirroring the 4 Amazon DynamoDB tables:
      - TravelGoUsers    -> data/users.json    (key: email)
      - TravelGoTrips    -> data/trips.json    (key: trip_id)
      - TravelGoHotels   -> data/hotels.json   (key: hotel_id)
      - TravelGoBookings -> data/bookings.json (key: booking_id)
    """

    def __init__(self, mode: str) -> None:
        self.mode = mode
        self._lock = threading.RLock()

        if self.mode == "aws":
            if not BOTO3_AVAILABLE:
                raise RuntimeError(
                    "STORAGE_MODE=aws requires boto3. Install it via: pip install boto3"
                )
            self.dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
            self.sns = boto3.client("sns", region_name=AWS_REGION)
            self.users_table = self.dynamodb.Table(DYNAMODB_USERS_TABLE)
            self.trips_table = self.dynamodb.Table(DYNAMODB_TRIPS_TABLE)
            self.hotels_table = self.dynamodb.Table(DYNAMODB_HOTELS_TABLE)
            self.bookings_table = self.dynamodb.Table(DYNAMODB_BOOKINGS_TABLE)
        else:
            self.data_dir = LOCAL_DATA_DIR
            self.data_dir.mkdir(parents=True, exist_ok=True)
            self.users_file = self.data_dir / "users.json"
            self.trips_file = self.data_dir / "trips.json"
            self.hotels_file = self.data_dir / "hotels.json"
            self.bookings_file = self.data_dir / "bookings.json"
            self.notifications_log = self.data_dir / "notifications.log"
            self._init_local_files()

    # ---------- Local JSON helpers ----------

    def _read_json(self, path: Path) -> list[dict[str, Any]]:
        if not path.exists():
            return []
        try:
            raw = path.read_text(encoding="utf-8").strip()
            if not raw:
                return []
            data = json.loads(raw)
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError) as exc:
            app.logger.error("Failed reading %s: %s", path.name, exc)
            return []

    def _write_json(self, path: Path, records: list[dict[str, Any]]) -> None:
        """Atomic write prevents half-written JSON files if the server restarts mid-write."""
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                json.dump(records, tmp_file, indent=2, ensure_ascii=False)
            os.replace(temp_name, path)
        except Exception:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
            raise

    def _init_local_files(self) -> None:
        with self._lock:
            if not self.users_file.exists():
                self._write_json(self.users_file, [])
            if not self.bookings_file.exists():
                self._write_json(self.bookings_file, [])
            if not self.trips_file.exists() or not self._read_json(self.trips_file):
                self._write_json(self.trips_file, SAMPLE_TRIPS)
            if not self.hotels_file.exists() or not self._read_json(self.hotels_file):
                self._write_json(self.hotels_file, SAMPLE_HOTELS)
            if not self.notifications_log.exists():
                self.notifications_log.write_text(
                    "# TravelGo Local Notification Log (SIMULATION ONLY - No real emails are sent)\n",
                    encoding="utf-8",
                )

    # ---------- AWS Scan helper ----------

    def _dynamo_scan_all(self, table: Any) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        kwargs: dict[str, Any] = {}
        while True:
            response = table.scan(**kwargs)
            items.extend(_from_dynamodb_item(i) for i in response.get("Items", []))
            last_key = response.get("LastEvaluatedKey")
            if not last_key:
                break
            kwargs["ExclusiveStartKey"] = last_key
        return items

    # ---------- Users ----------

    def get_user(self, email: str) -> dict[str, Any] | None:
        norm_email = _normalize_email(email)
        if not norm_email:
            return None
        if self.mode == "aws":
            resp = self.users_table.get_item(Key={"email": norm_email})
            item = resp.get("Item")
            return _from_dynamodb_item(item) if item else None

        with self._lock:
            for user in self._read_json(self.users_file):
                if _normalize_email(user.get("email", "")) == norm_email:
                    return dict(user)
        return None

    def create_user(self, user_record: dict[str, Any]) -> bool:
        """Returns False if email already exists; True when created."""
        user_record = dict(user_record)
        user_record["email"] = _normalize_email(user_record["email"])

        if self.mode == "aws":
            try:
                self.users_table.put_item(
                    Item=_to_dynamodb_item(user_record),
                    ConditionExpression="attribute_not_exists(email)",
                )
                return True
            except ClientError as exc:
                if exc.response.get("Error", {}).get("Code") == "ConditionalCheckFailedException":
                    return False
                raise

        with self._lock:
            users = self._read_json(self.users_file)
            if any(_normalize_email(u.get("email", "")) == user_record["email"] for u in users):
                return False
            users.append(user_record)
            self._write_json(self.users_file, users)
            return True

    # ---------- Trips (Buses, Flights, Trains) ----------

    def list_trips(self, category: str | None = None) -> list[dict[str, Any]]:
        if self.mode == "aws":
            trips = self._dynamo_scan_all(self.trips_table)
        else:
            with self._lock:
                trips = self._read_json(self.trips_file)
        if category:
            trips = [t for t in trips if t.get("category") == category]
        return sorted(trips, key=lambda t: t.get("trip_id", ""))

    def get_trip(self, trip_id: str) -> dict[str, Any] | None:
        if self.mode == "aws":
            resp = self.trips_table.get_item(Key={"trip_id": trip_id})
            item = resp.get("Item")
            return _from_dynamodb_item(item) if item else None

        with self._lock:
            for trip in self._read_json(self.trips_file):
                if trip.get("trip_id") == trip_id:
                    return dict(trip)
        return None

    def update_trip(self, trip: dict[str, Any]) -> None:
        if self.mode == "aws":
            self.trips_table.put_item(Item=_to_dynamodb_item(trip))
            return

        with self._lock:
            trips = self._read_json(self.trips_file)
            for idx, existing in enumerate(trips):
                if existing.get("trip_id") == trip.get("trip_id"):
                    trips[idx] = trip
                    self._write_json(self.trips_file, trips)
                    return

    # ---------- Hotels ----------

    def list_hotels(self) -> list[dict[str, Any]]:
        if self.mode == "aws":
            hotels = self._dynamo_scan_all(self.hotels_table)
        else:
            with self._lock:
                hotels = self._read_json(self.hotels_file)
        return sorted(hotels, key=lambda h: h.get("hotel_id", ""))

    def get_hotel(self, hotel_id: str) -> dict[str, Any] | None:
        if self.mode == "aws":
            resp = self.hotels_table.get_item(Key={"hotel_id": hotel_id})
            item = resp.get("Item")
            return _from_dynamodb_item(item) if item else None

        with self._lock:
            for hotel in self._read_json(self.hotels_file):
                if hotel.get("hotel_id") == hotel_id:
                    return dict(hotel)
        return None

    def update_hotel(self, hotel: dict[str, Any]) -> None:
        if self.mode == "aws":
            self.hotels_table.put_item(Item=_to_dynamodb_item(hotel))
            return

        with self._lock:
            hotels = self._read_json(self.hotels_file)
            for idx, existing in enumerate(hotels):
                if existing.get("hotel_id") == hotel.get("hotel_id"):
                    hotels[idx] = hotel
                    self._write_json(self.hotels_file, hotels)
                    return

    # ---------- Bookings ----------

    def create_booking(self, booking: dict[str, Any]) -> None:
        if self.mode == "aws":
            self.bookings_table.put_item(Item=_to_dynamodb_item(booking))
            return

        with self._lock:
            bookings = self._read_json(self.bookings_file)
            bookings.append(booking)
            self._write_json(self.bookings_file, bookings)

    def get_booking(self, booking_id: str) -> dict[str, Any] | None:
        if self.mode == "aws":
            resp = self.bookings_table.get_item(Key={"booking_id": booking_id})
            item = resp.get("Item")
            return _from_dynamodb_item(item) if item else None

        with self._lock:
            for booking in self._read_json(self.bookings_file):
                if booking.get("booking_id") == booking_id:
                    return dict(booking)
        return None

    def list_bookings_for_user(self, email: str) -> list[dict[str, Any]]:
        norm_email = _normalize_email(email)
        if self.mode == "aws":
            bookings = self._dynamo_scan_all(self.bookings_table)
        else:
            with self._lock:
                bookings = self._read_json(self.bookings_file)
        user_bookings = [
            b for b in bookings if _normalize_email(b.get("user_email", "")) == norm_email
        ]
        return sorted(user_bookings, key=lambda b: b.get("booked_at", ""), reverse=True)

    def list_all_bookings(self) -> list[dict[str, Any]]:
        if self.mode == "aws":
            return self._dynamo_scan_all(self.bookings_table)
        with self._lock:
            return self._read_json(self.bookings_file)

    def update_booking(self, booking: dict[str, Any]) -> None:
        if self.mode == "aws":
            self.bookings_table.put_item(Item=_to_dynamodb_item(booking))
            return

        with self._lock:
            bookings = self._read_json(self.bookings_file)
            for idx, existing in enumerate(bookings):
                if existing.get("booking_id") == booking.get("booking_id"):
                    bookings[idx] = booking
                    self._write_json(self.bookings_file, bookings)
                    return

    def get_booked_seats(self, trip_id: str, travel_date: str) -> list[str]:
        """Return pre-occupied + actively booked seats for a bus trip on a given date."""
        trip = self.get_trip(trip_id)
        occupied = set(trip.get("prebooked_seats", [])) if trip else set()
        for booking in self.list_all_bookings():
            if (
                booking.get("item_id") == trip_id
                and booking.get("travel_date") == travel_date
                and booking.get("status") == "Confirmed"
            ):
                for seat in booking.get("selected_seats", []):
                    occupied.add(seat)
        return sorted(occupied)

    # ---------- Notifications (Local Log vs Amazon SNS) ----------

    def send_notification(
        self,
        event_type: str,
        subject: str,
        message: str,
        recipient_email: str,
    ) -> dict[str, Any]:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if self.mode == "aws":
            if not SNS_TOPIC_ARN:
                app.logger.warning("SNS_TOPIC_ARN is not set; skipping SNS publish.")
                return {
                    "ok": False,
                    "channel": "aws_sns",
                    "status_text": "SNS topic ARN not configured",
                    "timestamp": timestamp,
                }
            try:
                response = self.sns.publish(
                    TopicArn=SNS_TOPIC_ARN,
                    Subject=subject[:100],
                    Message=message,
                    MessageAttributes={
                        "event_type": {"DataType": "String", "StringValue": event_type},
                        "recipient": {"DataType": "String", "StringValue": recipient_email},
                    },
                )
                msg_id = response.get("MessageId", "unknown")
                return {
                    "ok": True,
                    "channel": "aws_sns",
                    "status_text": f"Published to Amazon SNS (MessageId: {msg_id})",
                    "timestamp": timestamp,
                }
            except (BotoCoreError, ClientError) as exc:
                app.logger.error("SNS publish error: %s", exc)
                return {
                    "ok": False,
                    "channel": "aws_sns",
                    "status_text": f"SNS publish failed: {exc}",
                    "timestamp": timestamp,
                }

        # Local simulation: clearly logged to file and console. No email is actually sent.
        log_entry = (
            f"[{timestamp}] [LOCAL SIMULATION] [{event_type}] "
            f"To: {recipient_email} | Subject: {subject} | {message.replace(chr(10), ' ')}\n"
        )
        with self._lock:
            with self.notifications_log.open("a", encoding="utf-8") as fh:
                fh.write(log_entry)
        app.logger.info(log_entry.strip())
        return {
            "ok": True,
            "channel": "local_simulation",
            "status_text": "Simulated notification logged locally in data/notifications.log (no real email sent).",
            "timestamp": timestamp,
        }

    def get_recent_notifications(self, recipient_email: str, limit: int = 5) -> list[str]:
        if self.mode == "aws" or not self.notifications_log.exists():
            return []
        marker = f"To: {_normalize_email(recipient_email)} |"
        with self._lock:
            lines = [
                line.strip()
                for line in self.notifications_log.read_text(encoding="utf-8").splitlines()
                if marker in line
            ]
        return list(reversed(lines[-limit:]))


store = TravelGoStore(STORAGE_MODE)


# =============================================================================
# 5. CSRF, AUTH HELPERS & TEMPLATE CONTEXT
# =============================================================================

def _get_csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_hex(24)
        session["csrf_token"] = token
    return token


def _validate_csrf() -> bool:
    expected = session.get("csrf_token", "")
    submitted = request.form.get("csrf_token", "") or request.headers.get("X-CSRF-Token", "")
    return bool(expected) and secrets.compare_digest(expected, submitted)


def login_required(view_func):
    """Protect routes that require an authenticated user session."""
    @functools.wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_email" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login", next=request.full_path if request.query_string else request.path))
        return view_func(*args, **kwargs)
    return wrapped


@app.before_request
def check_csrf_on_post():
    if request.method == "POST":
        if not _validate_csrf():
            flash("Your session expired or the request was invalid. Please try again.", "danger")
            return redirect(request.referrer or url_for("index"))


@app.context_processor
def inject_globals():
    return {
        "app_name": APP_NAME,
        "team_name": TEAM_NAME,
        "storage_mode": STORAGE_MODE,
        "category_meta": CATEGORY_META,
        "current_user": {
            "name": session.get("user_name"),
            "email": session.get("user_email"),
            "phone": session.get("user_phone"),
        }
        if "user_email" in session
        else None,
        "csrf_token": _get_csrf_token,
        "today_iso": date.today().isoformat(),
        "tomorrow_iso": _default_travel_date(1),
        "checkout_iso": _default_travel_date(3),
    }


@app.template_filter("inr")
def format_inr(value: Any) -> str:
    """Format numeric price in Indian Rupee grouping (e.g. ₹12,500)."""
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        return "₹0"
    s = str(abs(num))
    if len(s) > 3:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.insert(0, rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.insert(0, rest)
        formatted = ",".join(parts) + "," + last3
    else:
        formatted = s
    return f"-₹{formatted}" if num < 0 else f"₹{formatted}"


# =============================================================================
# 6. ROUTES - PUBLIC PAGES
# =============================================================================

@app.route("/")
def index():
    buses = store.list_trips("bus")
    flights = store.list_trips("flight")
    trains = store.list_trips("train")
    hotels = store.list_hotels()

    counts = {
        "bus": len(buses),
        "flight": len(flights),
        "train": len(trains),
        "hotel": len(hotels),
    }
    all_cities = _extract_unique_cities(buses + flights + trains, ("origin", "destination"))
    hotel_cities = _extract_unique_cities(hotels, ("city",))

    return render_template(
        "index.html",
        destinations=FEATURED_DESTINATIONS,
        counts=counts,
        all_cities=all_cities,
        hotel_cities=hotel_cities,
    )


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "app": APP_NAME,
            "team": TEAM_NAME,
            "storage_mode": STORAGE_MODE,
            "timestamp": datetime.now().isoformat(),
        }
    )


# =============================================================================
# 7. ROUTES - AUTHENTICATION
# =============================================================================

@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_email" in session:
        return redirect(url_for("dashboard"))

    form_data = {"full_name": "", "email": "", "phone": ""}

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = _normalize_email(request.form.get("email", ""))
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        form_data = {"full_name": full_name, "email": email, "phone": phone}
        errors: list[str] = []

        if len(full_name) < 2:
            errors.append("Please enter your full name (at least 2 characters).")
        if not _is_valid_email(email):
            errors.append("Please enter a valid email address.")
        if not _is_valid_phone(phone):
            errors.append("Please enter a valid 10-digit phone number.")
        if len(password) < 8:
            errors.append("Password must be at least 8 characters long.")
        if password != confirm_password:
            errors.append("Password and confirm password do not match.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template("register.html", form_data=form_data), 400

        user_record = {
            "email": email,
            "full_name": full_name,
            "phone": _normalize_phone(phone),
            "password_hash": generate_password_hash(password),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        try:
            created = store.create_user(user_record)
        except Exception as exc:
            app.logger.error("Registration error: %s", exc)
            flash("Unable to complete registration right now. Please try again.", "danger")
            return render_template("register.html", form_data=form_data), 500

        if not created:
            flash("An account with this email already exists. Please log in instead.", "warning")
            return render_template("register.html", form_data=form_data), 409

        flash("Account created successfully! Please log in with your email and password.", "success")
        return redirect(url_for("login"))

    return render_template("register.html", form_data=form_data)


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_email" in session:
        return redirect(url_for("dashboard"))

    next_url = request.args.get("next", "")
    email_prefill = ""

    if request.method == "POST":
        email = _normalize_email(request.form.get("email", ""))
        password = request.form.get("password", "")
        next_url = request.form.get("next", "")
        email_prefill = email

        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template("login.html", email=email_prefill, next_url=next_url), 400

        try:
            user = store.get_user(email)
        except Exception as exc:
            app.logger.error("Login lookup error: %s", exc)
            flash("Unable to sign in right now. Please try again.", "danger")
            return render_template("login.html", email=email_prefill, next_url=next_url), 500

        if not user or not check_password_hash(user.get("password_hash", ""), password):
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("login.html", email=email_prefill, next_url=next_url), 401

        # Rotate session state cleanly on login.
        session.clear()
        session.permanent = True
        session["user_email"] = user["email"]
        session["user_name"] = user.get("full_name", "Traveller")
        session["user_phone"] = user.get("phone", "")
        _get_csrf_token()

        flash(f"Welcome back, {session['user_name']}!", "success")
        return redirect(_safe_next_url(next_url))

    return render_template("login.html", email=email_prefill, next_url=next_url)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out securely.", "info")
    return redirect(url_for("index"))


# =============================================================================
# 8. ROUTES - DASHBOARD
# =============================================================================

@app.route("/dashboard")
@login_required
def dashboard():
    bookings = store.list_bookings_for_user(session["user_email"])
    active_bookings = [b for b in bookings if b.get("status") == "Confirmed"]
    cancelled_bookings = [b for b in bookings if b.get("status") == "Cancelled"]

    by_category = {"bus": 0, "flight": 0, "train": 0, "hotel": 0}
    total_spent = 0
    for booking in active_bookings:
        cat = booking.get("category", "")
        if cat in by_category:
            by_category[cat] += 1
        total_spent += int(round(float(booking.get("total_amount", 0))))

    recent_notifications = store.get_recent_notifications(session["user_email"], limit=4)

    return render_template(
        "dashboard.html",
        bookings=bookings[:5],
        total_bookings=len(bookings),
        active_count=len(active_bookings),
        cancelled_count=len(cancelled_bookings),
        total_spent=total_spent,
        by_category=by_category,
        recent_notifications=recent_notifications,
    )


# =============================================================================
# 9. ROUTES - TRAVEL SEARCH & LISTINGS
# =============================================================================

def _filter_trips(
    trips: list[dict[str, Any]],
    origin: str,
    destination: str,
) -> list[dict[str, Any]]:
    o = origin.strip().lower()
    d = destination.strip().lower()
    results = []
    for trip in trips:
        trip_origin = str(trip.get("origin", "")).lower()
        trip_dest = str(trip.get("destination", "")).lower()
        if o and o not in trip_origin:
            continue
        if d and d not in trip_dest:
            continue
        results.append(trip)
    return results


@app.route("/buses")
def buses():
    all_buses = store.list_trips("bus")
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    travel_date = request.args.get("travel_date", _default_travel_date(1)).strip()
    passengers = request.args.get("passengers", "1").strip()
    bus_type = request.args.get("bus_type", "").strip()

    try:
        pax = max(1, min(6, int(passengers)))
    except ValueError:
        pax = 1

    if not _parse_iso_date(travel_date):
        travel_date = _default_travel_date(1)

    results = _filter_trips(all_buses, origin, destination)
    if bus_type:
        results = [b for b in results if b.get("bus_type", "").lower() == bus_type.lower()]

    # Attach live available seat count for the requested travel date.
    enriched = []
    for bus in results:
        bus_copy = dict(bus)
        occupied = store.get_booked_seats(bus["trip_id"], travel_date)
        bus_copy["available_seats"] = max(0, int(bus.get("total_seats", 24)) - len(occupied))
        enriched.append(bus_copy)

    cities = _extract_unique_cities(all_buses, ("origin", "destination"))
    bus_types = sorted({b.get("bus_type", "") for b in all_buses if b.get("bus_type")})

    return render_template(
        "buses.html",
        buses=enriched,
        cities=cities,
        bus_types=bus_types,
        search={
            "origin": origin,
            "destination": destination,
            "travel_date": travel_date,
            "passengers": pax,
            "bus_type": bus_type,
        },
        searched=bool(origin or destination or bus_type),
    )


@app.route("/flights")
def flights():
    all_flights = store.list_trips("flight")
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    travel_date = request.args.get("travel_date", _default_travel_date(2)).strip()
    passengers = request.args.get("passengers", "1").strip()
    stops = request.args.get("stops", "").strip()

    try:
        pax = max(1, min(6, int(passengers)))
    except ValueError:
        pax = 1

    if not _parse_iso_date(travel_date):
        travel_date = _default_travel_date(2)

    results = _filter_trips(all_flights, origin, destination)
    if stops == "non-stop":
        results = [f for f in results if "non-stop" in str(f.get("stops", "")).lower()]
    elif stops == "1-stop":
        results = [f for f in results if "1 stop" in str(f.get("stops", "")).lower()]

    cities = _extract_unique_cities(all_flights, ("origin", "destination"))

    return render_template(
        "flights.html",
        flights=results,
        cities=cities,
        search={
            "origin": origin,
            "destination": destination,
            "travel_date": travel_date,
            "passengers": pax,
            "stops": stops,
        },
        searched=bool(origin or destination or stops),
    )


@app.route("/trains")
def trains():
    all_trains = store.list_trips("train")
    origin = request.args.get("origin", "").strip()
    destination = request.args.get("destination", "").strip()
    travel_date = request.args.get("travel_date", _default_travel_date(2)).strip()
    travel_class = request.args.get("travel_class", "").strip().upper()

    if not _parse_iso_date(travel_date):
        travel_date = _default_travel_date(2)

    results = _filter_trips(all_trains, origin, destination)
    if travel_class:
        results = [t for t in results if travel_class in t.get("classes", {})]

    cities = _extract_unique_cities(all_trains, ("origin", "destination"))
    class_options = [
        ("SL", "Sleeper (SL)"),
        ("3A", "AC 3-Tier (3A)"),
        ("2A", "AC 2-Tier (2A)"),
        ("1A", "AC First Class (1A)"),
        ("CC", "AC Chair Car (CC)"),
        ("EC", "Executive Chair Car (EC)"),
    ]

    return render_template(
        "trains.html",
        trains=results,
        cities=cities,
        class_options=class_options,
        search={
            "origin": origin,
            "destination": destination,
            "travel_date": travel_date,
            "travel_class": travel_class,
        },
        searched=bool(origin or destination or travel_class),
    )


@app.route("/hotels")
def hotels():
    all_hotels = store.list_hotels()
    city = request.args.get("city", "").strip()
    check_in = request.args.get("check_in", _default_travel_date(2)).strip()
    check_out = request.args.get("check_out", _default_travel_date(4)).strip()
    guests = request.args.get("guests", "2").strip()
    tier = request.args.get("tier", "").strip()
    sort_by = request.args.get("sort", "recommended").strip()

    try:
        guest_count = max(1, min(8, int(guests)))
    except ValueError:
        guest_count = 2

    ci_date = _parse_iso_date(check_in) or (date.today() + timedelta(days=2))
    co_date = _parse_iso_date(check_out) or (ci_date + timedelta(days=2))
    if co_date <= ci_date:
        co_date = ci_date + timedelta(days=1)

    nights = max(1, (co_date - ci_date).days)

    results = []
    for hotel in all_hotels:
        if city and city.lower() not in f"{hotel.get('city', '')} {hotel.get('location', '')}".lower():
            continue
        if tier and hotel.get("tier", "").lower() != tier.lower():
            continue
        results.append(hotel)

    if sort_by == "price_asc":
        results.sort(key=lambda h: h.get("price_per_night", 0))
    elif sort_by == "price_desc":
        results.sort(key=lambda h: h.get("price_per_night", 0), reverse=True)
    elif sort_by == "rating":
        results.sort(key=lambda h: h.get("rating", 0), reverse=True)

    cities = _extract_unique_cities(all_hotels, ("city",))

    return render_template(
        "hotels.html",
        hotels=results,
        cities=cities,
        nights=nights,
        search={
            "city": city,
            "check_in": ci_date.isoformat(),
            "check_out": co_date.isoformat(),
            "guests": guest_count,
            "tier": tier,
            "sort": sort_by,
        },
        searched=bool(city or tier),
    )


# =============================================================================
# 10. API - LIVE SEAT STATUS FOR BUS SEAT MAP
# =============================================================================

@app.route("/api/booked-seats/<trip_id>")
def api_booked_seats(trip_id: str):
    travel_date = request.args.get("travel_date", _default_travel_date(1)).strip()
    if not _parse_iso_date(travel_date):
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400
    trip = store.get_trip(trip_id)
    if not trip or trip.get("category") != "bus":
        return jsonify({"error": "Bus not found."}), 404
    occupied = store.get_booked_seats(trip_id, travel_date)
    return jsonify({"trip_id": trip_id, "travel_date": travel_date, "booked_seats": occupied})


# =============================================================================
# 11. ROUTES - BOOKING, CONFIRMATION, MY BOOKINGS, CANCELLATION
# =============================================================================

@app.route("/book/<category>/<item_id>", methods=["GET", "POST"])
@login_required
def book_item(category: str, item_id: str):
    category = category.strip().lower()
    if category not in CATEGORY_META:
        abort(404)

    if category == "hotel":
        item = store.get_hotel(item_id)
    else:
        item = store.get_trip(item_id)
        if item and item.get("category") != category:
            item = None

    if not item:
        flash("Sorry, the selected travel service could not be found.", "danger")
        return redirect(url_for(CATEGORY_META[category]["route"]))

    # Initial defaults from query parameters
    travel_date = request.values.get("travel_date", _default_travel_date(1)).strip()
    if not _parse_iso_date(travel_date):
        travel_date = _default_travel_date(1)

    check_in = request.values.get("check_in", _default_travel_date(2)).strip()
    check_out = request.values.get("check_out", _default_travel_date(4)).strip()
    try:
        passengers = max(1, min(6, int(request.values.get("passengers", request.values.get("guests", "1")))))
    except ValueError:
        passengers = 1

    try:
        rooms = max(1, min(5, int(request.values.get("rooms", "1"))))
    except ValueError:
        rooms = 1

    selected_class = request.values.get("travel_class", "").strip().upper()
    if category == "train":
        classes = item.get("classes", {})
        if selected_class not in classes:
            selected_class = next(iter(classes.keys()), "")

    booked_seats = store.get_booked_seats(item_id, travel_date) if category == "bus" else []

    if request.method == "POST":
        contact_name = request.form.get("passenger_name", "").strip()
        contact_email = _normalize_email(request.form.get("contact_email", session["user_email"]))
        contact_phone = request.form.get("contact_phone", session.get("user_phone", "")).strip()
        special_note = request.form.get("special_note", "").strip()[:200]

        errors: list[str] = []
        if len(contact_name) < 2:
            errors.append("Please enter the primary passenger/guest name.")
        if not _is_valid_email(contact_email):
            errors.append("Please enter a valid contact email.")
        if not _is_valid_phone(contact_phone):
            errors.append("Please enter a valid 10-digit contact phone number.")

        booking_details: dict[str, Any] = {}
        unit_price = 0
        total_amount = 0
        booking_date_label = travel_date

        # --- Category-specific validation & SERVER-SIDE price calculation ---
        if category == "bus":
            t_date = _parse_iso_date(travel_date)
            if not t_date or t_date < date.today():
                errors.append("Please choose a valid journey date (today or later).")

            raw_seats = request.form.get("selected_seats", "").strip()
            selected_seats = [s.strip().upper() for s in raw_seats.split(",") if s.strip()]
            # Deduplicate while keeping order
            selected_seats = list(dict.fromkeys(selected_seats))

            if not selected_seats:
                errors.append("Please select at least 1 seat from the bus seat map.")
            elif len(selected_seats) > 6:
                errors.append("You can select a maximum of 6 seats per booking.")
            else:
                invalid_seats = [s for s in selected_seats if s not in ALL_BUS_SEATS]
                if invalid_seats:
                    errors.append(f"Invalid seat selection: {', '.join(invalid_seats)}.")
                currently_booked = set(store.get_booked_seats(item_id, travel_date))
                conflicts = [s for s in selected_seats if s in currently_booked]
                if conflicts:
                    errors.append(
                        f"Seat(s) already booked for {travel_date}: {', '.join(conflicts)}. Please pick different seats."
                    )

            passengers = len(selected_seats) if selected_seats else passengers
            unit_price = int(item.get("base_price", 0))
            total_amount = unit_price * passengers
            booking_details = {
                "title": f"{item['origin']} to {item['destination']}",
                "subtitle": f"{item['operator']} • {item['service_name']}",
                "origin": item["origin"],
                "destination": item["destination"],
                "departure_time": item["departure_time"],
                "arrival_time": item["arrival_time"],
                "duration": item["duration"],
                "bus_type": item.get("bus_type", ""),
                "selected_seats": selected_seats,
                "passengers": passengers,
            }

        elif category == "flight":
            t_date = _parse_iso_date(travel_date)
            if not t_date or t_date < date.today():
                errors.append("Please choose a valid travel date (today or later).")
            available = int(item.get("seats_available", 0))
            if passengers > available:
                errors.append(f"Only {available} seat(s) are currently available on this flight.")

            unit_price = int(item.get("base_price", 0))
            total_amount = unit_price * passengers
            booking_details = {
                "title": f"{item['origin']} to {item['destination']}",
                "subtitle": f"{item['operator']} • Flight {item['service_name']}",
                "origin": item["origin"],
                "destination": item["destination"],
                "departure_time": item["departure_time"],
                "arrival_time": item["arrival_time"],
                "duration": item["duration"],
                "stops": item.get("stops", "Non-stop"),
                "cabin_class": item.get("cabin_class", "Economy"),
                "baggage": item.get("baggage", ""),
                "passengers": passengers,
            }

        elif category == "train":
            t_date = _parse_iso_date(travel_date)
            if not t_date or t_date < date.today():
                errors.append("Please choose a valid journey date (today or later).")
            classes = item.get("classes", {})
            cls_info = classes.get(selected_class)
            if not cls_info:
                errors.append("Please select a valid train travel class.")
            else:
                avail = int(cls_info.get("available", 0))
                if passengers > avail:
                    errors.append(f"Only {avail} seat(s) available in {cls_info['label']}.")
                unit_price = int(cls_info.get("price", 0))
                total_amount = unit_price * passengers

            booking_details = {
                "title": f"{item['origin']} to {item['destination']}",
                "subtitle": f"{item['train_number']} • {item['service_name']}",
                "origin": item["origin"],
                "destination": item["destination"],
                "departure_time": item["departure_time"],
                "arrival_time": item["arrival_time"],
                "duration": item["duration"],
                "travel_class": selected_class,
                "travel_class_label": cls_info["label"] if cls_info else selected_class,
                "passengers": passengers,
            }

        elif category == "hotel":
            ci = _parse_iso_date(check_in)
            co = _parse_iso_date(check_out)
            if not ci or ci < date.today():
                errors.append("Check-in date must be today or later.")
            if not co or (ci and co <= ci):
                errors.append("Check-out date must be after the check-in date.")
            nights = (co - ci).days if (ci and co and co > ci) else 1
            if nights > 30:
                errors.append("Maximum demo booking stay is 30 nights.")

            rooms_avail = int(item.get("rooms_available", 0))
            if rooms > rooms_avail:
                errors.append(f"Only {rooms_avail} room(s) currently available at this hotel.")

            unit_price = int(item.get("price_per_night", 0))
            total_amount = unit_price * nights * rooms
            booking_date_label = ci.isoformat() if ci else check_in
            booking_details = {
                "title": item["name"],
                "subtitle": f"{item['location']}, {item['city']}",
                "city": item["city"],
                "tier": item["tier"],
                "check_in": check_in,
                "check_out": check_out,
                "nights": nights,
                "rooms": rooms,
                "guests": passengers,
            }

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "booking.html",
                mode="form",
                category=category,
                meta=CATEGORY_META[category],
                item=item,
                travel_date=travel_date,
                check_in=check_in,
                check_out=check_out,
                passengers=passengers,
                rooms=rooms,
                selected_class=selected_class,
                seat_rows=BUS_SEAT_ROWS,
                booked_seats=booked_seats,
                form_values=request.form,
            ), 400

        # Persist inventory updates cleanly
        try:
            if category == "flight":
                item["seats_available"] = max(0, int(item.get("seats_available", 0)) - passengers)
                store.update_trip(item)
            elif category == "train":
                item["classes"][selected_class]["available"] = max(
                    0, int(item["classes"][selected_class].get("available", 0)) - passengers
                )
                store.update_trip(item)
            elif category == "hotel":
                item["rooms_available"] = max(0, int(item.get("rooms_available", 0)) - rooms)
                store.update_hotel(item)

            booking_id = _generate_booking_id(category)
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            booking_record: dict[str, Any] = {
                "booking_id": booking_id,
                "user_email": session["user_email"],
                "user_name": session["user_name"],
                "category": category,
                "item_id": item_id,
                "title": booking_details["title"],
                "subtitle": booking_details["subtitle"],
                "travel_date": booking_date_label,
                "passenger_name": contact_name,
                "contact_email": contact_email,
                "contact_phone": _normalize_phone(contact_phone),
                "special_note": special_note,
                "unit_price": unit_price,
                "total_amount": total_amount,
                "status": "Confirmed",
                "is_demo": True,
                "booked_at": now_str,
                "cancelled_at": None,
                "details": booking_details,
                # Keep top-level selected_seats for fast bus conflict checks
                "selected_seats": booking_details.get("selected_seats", []),
            }

            notif = store.send_notification(
                event_type="BOOKING_CONFIRMED",
                subject=f"TravelGo Demo Booking Confirmed: {booking_id}",
                message=(
                    f"Hello {contact_name}, your DEMO {category} booking ({booking_id}) "
                    f"for {booking_details['title']} on {booking_date_label} is confirmed. "
                    f"Total: {format_inr(total_amount)}."
                ),
                recipient_email=session["user_email"],
            )
            booking_record["notification"] = notif
            store.create_booking(booking_record)
        except Exception as exc:
            app.logger.error("Booking creation error: %s", exc)
            flash("Unable to complete booking right now. Please try again.", "danger")
            return redirect(url_for("book_item", category=category, item_id=item_id))

        flash(f"Demo booking {booking_id} confirmed successfully!", "success")
        return redirect(url_for("booking_confirmation", booking_id=booking_id))

    return render_template(
        "booking.html",
        mode="form",
        category=category,
        meta=CATEGORY_META[category],
        item=item,
        travel_date=travel_date,
        check_in=check_in,
        check_out=check_out,
        passengers=passengers,
        rooms=rooms,
        selected_class=selected_class,
        seat_rows=BUS_SEAT_ROWS,
        booked_seats=booked_seats,
        form_values={},
    )


@app.route("/booking/<booking_id>")
@login_required
def booking_confirmation(booking_id: str):
    booking = store.get_booking(booking_id)
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("my_bookings"))

    # Strict ownership check
    if _normalize_email(booking.get("user_email", "")) != _normalize_email(session["user_email"]):
        flash("You do not have permission to view this booking.", "danger")
        return redirect(url_for("my_bookings"))

    category = booking.get("category", "bus")
    return render_template(
        "booking.html",
        mode="confirmation",
        category=category,
        meta=CATEGORY_META.get(category, CATEGORY_META["bus"]),
        booking=booking,
    )


@app.route("/my-bookings")
@login_required
def my_bookings():
    category_filter = request.args.get("category", "").strip().lower()
    status_filter = request.args.get("status", "").strip().lower()

    bookings = store.list_bookings_for_user(session["user_email"])
    if category_filter in CATEGORY_META:
        bookings = [b for b in bookings if b.get("category") == category_filter]
    if status_filter in {"confirmed", "cancelled"}:
        bookings = [b for b in bookings if b.get("status", "").lower() == status_filter]

    return render_template(
        "my_bookings.html",
        bookings=bookings,
        category_filter=category_filter,
        status_filter=status_filter,
    )


@app.route("/cancel-booking/<booking_id>", methods=["POST"])
@login_required
def cancel_booking(booking_id: str):
    booking = store.get_booking(booking_id)
    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("my_bookings"))

    # Strict ownership check
    if _normalize_email(booking.get("user_email", "")) != _normalize_email(session["user_email"]):
        flash("You do not have permission to cancel this booking.", "danger")
        return redirect(url_for("my_bookings"))

    if booking.get("status") == "Cancelled":
        flash(f"Booking {booking_id} is already cancelled.", "info")
        return redirect(url_for("my_bookings"))

    try:
        # Restore inventory where applicable
        category = booking.get("category", "")
        details = booking.get("details", {})
        if category == "flight":
            trip = store.get_trip(booking["item_id"])
            if trip:
                trip["seats_available"] = int(trip.get("seats_available", 0)) + int(details.get("passengers", 1))
                store.update_trip(trip)
        elif category == "train":
            trip = store.get_trip(booking["item_id"])
            cls_code = details.get("travel_class")
            if trip and cls_code in trip.get("classes", {}):
                trip["classes"][cls_code]["available"] = (
                    int(trip["classes"][cls_code].get("available", 0))
                    + int(details.get("passengers", 1))
                )
                store.update_trip(trip)
        elif category == "hotel":
            hotel = store.get_hotel(booking["item_id"])
            if hotel:
                hotel["rooms_available"] = min(
                    int(hotel.get("total_rooms", 50)),
                    int(hotel.get("rooms_available", 0)) + int(details.get("rooms", 1)),
                )
                store.update_hotel(hotel)

        booking["status"] = "Cancelled"
        booking["cancelled_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        notif = store.send_notification(
            event_type="BOOKING_CANCELLED",
            subject=f"TravelGo Demo Booking Cancelled: {booking_id}",
            message=(
                f"Hello {booking.get('passenger_name', 'Traveller')}, your DEMO {category} booking "
                f"({booking_id}) for {booking.get('title', '')} has been cancelled."
            ),
            recipient_email=session["user_email"],
        )
        booking["cancellation_notification"] = notif
        store.update_booking(booking)
    except Exception as exc:
        app.logger.error("Cancellation error for %s: %s", booking_id, exc)
        flash("Unable to cancel this booking right now. Please try again.", "danger")
        return redirect(url_for("my_bookings"))

    flash(f"Booking {booking_id} has been cancelled.", "success")
    return redirect(url_for("my_bookings"))


# =============================================================================
# 12. ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def page_not_found(_error):
    return (
        render_template(
            "index.html",
            destinations=FEATURED_DESTINATIONS,
            counts={"bus": 0, "flight": 0, "train": 0, "hotel": 0},
            all_cities=[],
            hotel_cities=[],
            error_code=404,
            error_message="We could not find the page you were looking for.",
        ),
        404,
    )


@app.errorhandler(500)
def internal_error(_error):
    return (
        "<h1>500 - Internal Server Error</h1><p>Something went wrong on TravelGo. Please check server logs.</p>",
        500,
    )


# =============================================================================
# 13. AWS DYNAMODB SEEDING UTILITY & ENTRYPOINT
# =============================================================================

def seed_aws_tables() -> None:
    """Populate TravelGoTrips and TravelGoHotels in Amazon DynamoDB."""
    if not BOTO3_AVAILABLE:
        print("ERROR: boto3 is not installed. Run: pip install boto3")
        sys.exit(1)

    dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)
    trips_table = dynamodb.Table(DYNAMODB_TRIPS_TABLE)
    hotels_table = dynamodb.Table(DYNAMODB_HOTELS_TABLE)

    print(f"Seeding {len(SAMPLE_TRIPS)} trips into {DYNAMODB_TRIPS_TABLE} ({AWS_REGION})...")
    with trips_table.batch_writer() as batch:
        for trip in SAMPLE_TRIPS:
            batch.put_item(Item=_to_dynamodb_item(trip))

    print(f"Seeding {len(SAMPLE_HOTELS)} hotels into {DYNAMODB_HOTELS_TABLE} ({AWS_REGION})...")
    with hotels_table.batch_writer() as batch:
        for hotel in SAMPLE_HOTELS:
            batch.put_item(Item=_to_dynamodb_item(hotel))

    print("AWS DynamoDB sample data seeding complete!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="TravelGo Flask Application")
    parser.add_argument(
        "--seed-aws",
        action="store_true",
        help="Seed sample trips and hotels into configured Amazon DynamoDB tables",
    )
    args = parser.parse_args()

    if args.seed_aws:
        seed_aws_tables()
        sys.exit(0)

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    debug = os.getenv("FLASK_DEBUG", "true").strip().lower() == "true"

    print(f"Starting {APP_NAME} ({TEAM_NAME}) in [{STORAGE_MODE.upper()}] mode on http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
