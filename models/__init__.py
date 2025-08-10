from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .model import User  
from .model import ParkingLot
from .model import ParkingSpot
from .model import ParkingHistory