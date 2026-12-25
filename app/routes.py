from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User, Vehicle, Booking

main = Blueprint('main', __name__)

@main.route('/')
def home():
    vehicles = Vehicle.query.filter_by(available=True).limit(6).all()
    return render_template('index.html', vehicles=vehicles)

@main.route('/vehicles')
def vehicles():
    all_vehicles = Vehicle.query.all()
    return render_template('index.html', vehicles=all_vehicles)

@main.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')
        user = User(name=request.form['name'], email=request.form['email'], password=hashed)
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please login.', 'success')
        return redirect(url_for('main.login'))
    return render_template('register.html')

@main.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and bcrypt.check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('main.home'))
        else:
            flash('Wrong email or password', 'danger')
    return render_template('login.html')

@main.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('main.home'))

@main.route('/book/<int:vehicle_id>', methods=['GET', 'POST'])
@login_required
def book(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    if request.method == 'POST':
        booking = Booking(
            user_id=current_user.id,
            vehicle_id=vehicle.id,
            start_date=request.form['start_date'],
            end_date=request.form['end_date'],
            total_price=vehicle.price_per_day
        )
        db.session.add(booking)
        db.session.commit()
        flash('Booking Confirmed!', 'success')
        return redirect(url_for('main.home'))
    return render_template('booking.html', vehicle=vehicle)

@main.route('/my_bookings')
@login_required
def my_bookings():
    bookings = Booking.query.filter_by(user_id=current_user.id).all()
    return render_template('my_booking.html', bookings=bookings)
# ---------- ADMIN - FLEET MANAGEMENT ----------

@main.route('/admin')
@login_required
def admin():
    if current_user.email != 'admin@carrental.com':
        flash('Admin only!', 'danger')
        return redirect(url_for('main.home'))
    vehicles = Vehicle.query.all()
    bookings = Booking.query.all()
    return render_template('admin.html', vehicles=vehicles, bookings=bookings)

@main.route('/admin/add', methods=['GET', 'POST'])
@login_required
def add_car():
    if current_user.email != 'admin@carrental.com':
        return redirect(url_for('main.home'))
    if request.method == 'POST':
        car = Vehicle(
            name=request.form['name'],
            brand=request.form['brand'],
            price_per_day=float(request.form['price']),
            seats=int(request.form['seats']),
            image=request.form['image'],
            available=True
        )
        db.session.add(car)
        db.session.commit()
        flash('Car added!', 'success')
        return redirect(url_for('main.admin'))
    return render_template('add_car.html')

@main.route('/admin/delete/<int:car_id>')
@login_required
def delete_car(car_id):
    if current_user.email != 'admin@carrental.com':
        return redirect(url_for('main.home'))
    car = Vehicle.query.get_or_404(car_id)
    db.session.delete(car)
    db.session.commit()
    flash('Car deleted!', 'success')
    return redirect(url_for('main.admin'))