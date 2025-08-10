from . import db 
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    pincode = db.Column(db.String(10), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    parking_spots = db.relationship('ParkingSpot', backref='user')

class ParkingLot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    location=db.Column(db.String(100),nullable=False)
    address=db.Column(db.String(200),nullable=False)
    pincode=db.Column(db.String(10),nullable=False)
    price=db.Column(db.Float,nullable=False)
    spots=db.Column(db.Integer,nullable=False)
    parking_spots = db.relationship('ParkingSpot', backref='parking_lot')

class ParkingSpot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    parking_lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    spot_number = db.Column(db.Integer, nullable=False)  
    status = db.Column(db.String(20), default='available') 
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    vehical_no = db.Column(db.String(20), nullable=True)
    parked_in_time = db.Column(db.DateTime, nullable=True)
    parked_out_time = db.Column(db.DateTime, nullable=True)

class ParkingHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    parking_lot_id = db.Column(db.Integer, db.ForeignKey('parking_lot.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    vehical_no = db.Column(db.String(20), nullable=False)
    parked_in_time = db.Column(db.DateTime, nullable=False)
    parked_out_time = db.Column(db.DateTime, nullable=False)

    user = db.relationship('User', backref='parking_history')
    lot = db.relationship('ParkingLot')
    spot = db.relationship('ParkingSpot')


