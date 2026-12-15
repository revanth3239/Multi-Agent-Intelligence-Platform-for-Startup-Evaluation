"""
seed.py – Populate the database with 12 fictional startups and a demo user.

Idempotent: running it twice will not create duplicates.
Run with:  python seed.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from werkzeug.security import generate_password_hash

# Bootstrap the app context so we can use get_db()
from app import app
from models import get_db

DEMO_USER = {
    "first_name": "Demo",
    "last_name": "User",
    "email": "demo@investai.com",
    "password": "demo123",
    "role": "Investment Analyst",
    "organization": "InvestAI Platform",
    "bio": "Demo account for testing the platform.",
}

STARTUPS = [
    {
        "name": "NeuralEdge AI",
        "industry": "Artificial Intelligence",
        "founder": "Arjun Mehta",
        "location": "Hyderabad, India",
        "founded_year": 2021,
        "funding": 18_000_000,
        "employees": 120,
        "stage": "Series A",
        "revenue": 3_200_000,
        "growth_rate": 85,
        "description": "Enterprise AI platform for predictive analytics and automation.",
        "competitors": "DataRobot, C3.ai, Palantir",
    },
    {
        "name": "FinNova",
        "industry": "FinTech",
        "founder": "Priya Sharma",
        "location": "Bangalore, India",
        "founded_year": 2020,
        "funding": 9_000_000,
        "employees": 65,
        "stage": "Series A",
        "revenue": 1_500_000,
        "growth_rate": 60,
        "description": "AI-powered personal finance and investment management app.",
        "competitors": "Zerodha, Groww, ET Money",
    },
    {
        "name": "HealthSync",
        "industry": "HealthTech",
        "founder": "Ravi Kumar",
        "location": "Mumbai, India",
        "founded_year": 2022,
        "funding": 6_000_000,
        "employees": 40,
        "stage": "Seed",
        "revenue": 400_000,
        "growth_rate": 45,
        "description": "Remote patient monitoring and chronic disease management platform.",
        "competitors": "Practo, mfine",
    },
    {
        "name": "CloudStack Pro",
        "industry": "SaaS",
        "founder": "Anjali Nair",
        "location": "Pune, India",
        "founded_year": 2019,
        "funding": 4_000_000,
        "employees": 30,
        "stage": "Seed",
        "revenue": 280_000,
        "growth_rate": 20,
        "description": "DevOps automation and infrastructure management SaaS.",
        "competitors": "HashiCorp, Pulumi",
    },
    {
        "name": "EduBridge",
        "industry": "EdTech",
        "founder": "Karan Patel",
        "location": "Delhi, India",
        "founded_year": 2021,
        "funding": 3_500_000,
        "employees": 55,
        "stage": "Seed",
        "revenue": 600_000,
        "growth_rate": 50,
        "description": "AI-based adaptive learning platform for K-12 students.",
        "competitors": "BYJU's, Unacademy, Vedantu",
    },
    {
        "name": "GreenWatt Energy",
        "industry": "CleanTech",
        "founder": "Meera Iyer",
        "location": "Chennai, India",
        "founded_year": 2020,
        "funding": 12_000_000,
        "employees": 80,
        "stage": "Series A",
        "revenue": 2_000_000,
        "growth_rate": 70,
        "description": "IoT-enabled smart energy management for commercial buildings.",
        "competitors": "Enphase, Sense",
    },
    {
        "name": "CyberShield",
        "industry": "Cybersecurity",
        "founder": "Vikram Rao",
        "location": "Hyderabad, India",
        "founded_year": 2021,
        "funding": 7_000_000,
        "employees": 50,
        "stage": "Seed",
        "revenue": 900_000,
        "growth_rate": 55,
        "description": "Zero-trust network security platform for mid-market enterprises.",
        "competitors": "CrowdStrike, SentinelOne",
    },
    {
        "name": "AgriSense",
        "industry": "AgriTech",
        "founder": "Deepa Rani",
        "location": "Coimbatore, India",
        "founded_year": 2022,
        "funding": 2_000_000,
        "employees": 25,
        "stage": "Pre-Seed",
        "revenue": 80_000,
        "growth_rate": 30,
        "description": "Satellite and drone-based crop health monitoring for small farmers.",
        "competitors": "CropIn, Ninjacart",
    },
    {
        "name": "LogiRoute",
        "industry": "Logistics",
        "founder": "Suresh Naidu",
        "location": "Mumbai, India",
        "founded_year": 2020,
        "funding": 5_500_000,
        "employees": 70,
        "stage": "Series A",
        "revenue": 1_200_000,
        "growth_rate": 35,
        "description": "AI-powered last-mile delivery optimisation platform.",
        "competitors": "Delhivery, Shadowfax",
    },
    {
        "name": "MediChain",
        "industry": "HealthTech",
        "founder": "Ananya Singh",
        "location": "Bangalore, India",
        "founded_year": 2021,
        "funding": 4_500_000,
        "employees": 35,
        "stage": "Seed",
        "revenue": 300_000,
        "growth_rate": 40,
        "description": "Blockchain-based medical records and prescription management.",
        "competitors": "Practo, Apollo Pharmacy",
    },
    {
        "name": "PayQuick",
        "industry": "FinTech",
        "founder": "Rohit Jain",
        "location": "Delhi, India",
        "founded_year": 2022,
        "funding": 1_500_000,
        "employees": 18,
        "stage": "Pre-Seed",
        "revenue": 50_000,
        "growth_rate": 25,
        "description": "Instant cross-border payment solution for SMEs.",
        "competitors": "Razorpay, PayU, Paytm",
    },
    {
        "name": "DataMesh",
        "industry": "Artificial Intelligence",
        "founder": "Pooja Verma",
        "location": "Bengaluru, India",
        "founded_year": 2020,
        "funding": 8_000_000,
        "employees": 60,
        "stage": "Series A",
        "revenue": 1_800_000,
        "growth_rate": 65,
        "description": "Data mesh architecture platform enabling federated data governance.",
        "competitors": "Databricks, dbt Labs",
    },
]


def run():
    with app.app_context():
        db = get_db()

        # Demo user
        existing = db.execute(
            "SELECT id FROM users WHERE email = ?", (DEMO_USER["email"],)
        ).fetchone()
        if existing is None:
            db.execute(
                """INSERT INTO users
                       (first_name, last_name, email, password_hash, role, organization, bio)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    DEMO_USER["first_name"],
                    DEMO_USER["last_name"],
                    DEMO_USER["email"],
                    generate_password_hash(DEMO_USER["password"]),
                    DEMO_USER["role"],
                    DEMO_USER["organization"],
                    DEMO_USER["bio"],
                )
            )
            print(f"  Created demo user: {DEMO_USER['email']} / {DEMO_USER['password']}")
        else:
            print(f"  Demo user already exists: {DEMO_USER['email']}")

        # Startups
        inserted = 0
        for s in STARTUPS:
            exists = db.execute(
                "SELECT id FROM startups WHERE name = ?", (s["name"],)
            ).fetchone()
            if exists is None:
                db.execute(
                    """INSERT INTO startups
                           (name, industry, founder, location, founded_year, funding,
                            employees, stage, revenue, growth_rate, description, competitors)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        s["name"], s["industry"], s["founder"], s["location"],
                        s["founded_year"], s["funding"], s["employees"], s["stage"],
                        s["revenue"], s["growth_rate"], s["description"], s["competitors"],
                    )
                )
                inserted += 1

        db.commit()
        print(f"  Inserted {inserted} new startup(s). Total: {len(STARTUPS)} in list.")
        print("Seed complete.")


if __name__ == "__main__":
    run()
