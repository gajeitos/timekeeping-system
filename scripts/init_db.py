"""
Script to initialize the database with sample data
Run: python scripts/init_db.py
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.database import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.location import Location
from app.utils.security import get_password_hash
from decimal import Decimal


def init_database():
    """Initialize database with sample data"""

    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Check if admin user already exists
        existing_admin = db.query(User).filter(User.email == "admin@example.com").first()

        if existing_admin:
            print("Database already initialized. Admin user exists.")
            return

        print("Creating admin user...")
        admin_user = User(
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN,
            is_active=True
        )
        db.add(admin_user)

        print("Creating sample employee users...")
        employees = [
            User(
                email="john.doe@example.com",
                password_hash=get_password_hash("password123"),
                first_name="John",
                last_name="Doe",
                role=UserRole.EMPLOYEE,
                is_active=True
            ),
            User(
                email="jane.smith@example.com",
                password_hash=get_password_hash("password123"),
                first_name="Jane",
                last_name="Smith",
                role=UserRole.EMPLOYEE,
                is_active=True
            ),
            User(
                email="bob.johnson@example.com",
                password_hash=get_password_hash("password123"),
                first_name="Bob",
                last_name="Johnson",
                role=UserRole.EMPLOYEE,
                is_active=True
            )
        ]

        for employee in employees:
            db.add(employee)

        print("Creating sample locations...")
        locations = [
            Location(
                name="Main Office",
                address="123 Main Street, New York, NY 10001",
                latitude=Decimal("40.7128"),
                longitude=Decimal("-74.0060"),
                radius_meters=50,
                is_active=True
            ),
            Location(
                name="Branch Office",
                address="456 Oak Avenue, Los Angeles, CA 90001",
                latitude=Decimal("34.0522"),
                longitude=Decimal("-118.2437"),
                radius_meters=75,
                is_active=True
            ),
            Location(
                name="Warehouse",
                address="789 Industrial Blvd, Chicago, IL 60601",
                latitude=Decimal("41.8781"),
                longitude=Decimal("-87.6298"),
                radius_meters=100,
                is_active=True
            )
        ]

        for location in locations:
            db.add(location)

        db.commit()

        print("\n" + "="*60)
        print("Database initialized successfully!")
        print("="*60)
        print("\nSample credentials:")
        print("-" * 60)
        print("Admin User:")
        print("  Email: admin@example.com")
        print("  Password: admin123")
        print("\nEmployee Users:")
        print("  Email: john.doe@example.com")
        print("  Password: password123")
        print("\n  Email: jane.smith@example.com")
        print("  Password: password123")
        print("\n  Email: bob.johnson@example.com")
        print("  Password: password123")
        print("\nSample Locations:")
        print("  - Main Office (New York)")
        print("  - Branch Office (Los Angeles)")
        print("  - Warehouse (Chicago)")
        print("="*60)

    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
