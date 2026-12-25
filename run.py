print("HELLO - run.py start ayyindi")
from app import create_app, db
from app.models import User, Vehicle, Booking

app = create_app()

with app.app_context():
    db.create_all()
    # Sample cars - okkasari matrame add avtundi
    if Vehicle.query.count() == 0:
        cars = [
            Vehicle(name="Swift Dzire", brand="Maruti", price_per_day=1500, seats=5, description="Comfortable sedan for city travel"),
            Vehicle(name="Innova Crysta", brand="Toyota", price_per_day=3000, seats=7, description="Spacious SUV for family trips"),
            Vehicle(name="Creta", brand="Hyundai", price_per_day=2500, seats=5, description="Stylish SUV with good mileage"),
        ]
        db.session.add_all(cars)
        db.session.commit()
        print("Sample cars added!")

if __name__ == '__main__':
    app.run(debug=True)