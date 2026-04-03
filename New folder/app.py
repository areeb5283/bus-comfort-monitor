from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import os

app = Flask(__name__)
CORS(app)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'bus_monitor.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class Driver(db.Model):
    __tablename__ = 'drivers'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    license_number = db.Column(db.String(50), unique=True, nullable=False)
    phone = db.Column(db.String(15))
    email = db.Column(db.String(100))
    experience_years = db.Column(db.Integer)
    join_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    
    # Relationship
    buses = db.relationship('Bus', back_populates='driver')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'license_number': self.license_number,
            'phone': self.phone,
            'email': self.email,
            'experience_years': self.experience_years,
            'join_date': self.join_date.isoformat() if self.join_date else None,
            'status': self.status
        }


class Conductor(db.Model):
    __tablename__ = 'conductors'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    phone = db.Column(db.String(15))
    email = db.Column(db.String(100))
    join_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    
    # Relationship
    buses = db.relationship('Bus', back_populates='conductor')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'employee_id': self.employee_id,
            'phone': self.phone,
            'email': self.email,
            'join_date': self.join_date.isoformat() if self.join_date else None,
            'status': self.status
        }


class Bus(db.Model):
    __tablename__ = 'buses'
    
    id = db.Column(db.Integer, primary_key=True)
    registration_number = db.Column(db.String(50), unique=True, nullable=False)
    bus_type = db.Column(db.String(100), nullable=False)
    puc_expiry = db.Column(db.Date)
    fitness_expiry = db.Column(db.Date)
    status = db.Column(db.String(20), default='active')
    
    # Foreign Keys
    driver_id = db.Column(db.Integer, db.ForeignKey('drivers.id'))
    conductor_id = db.Column(db.Integer, db.ForeignKey('conductors.id'))
    
    # Relationships
    driver = db.relationship('Driver', back_populates='buses')
    conductor = db.relationship('Conductor', back_populates='buses')
    maintenance_records = db.relationship('MaintenanceRecord', back_populates='bus', cascade='all, delete-orphan')
    comfort_metrics = db.relationship('ComfortMetric', back_populates='bus', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'registration_number': self.registration_number,
            'bus_type': self.bus_type,
            'puc_expiry': self.puc_expiry.isoformat() if self.puc_expiry else None,
            'fitness_expiry': self.fitness_expiry.isoformat() if self.fitness_expiry else None,
            'status': self.status,
            'driver': self.driver.to_dict() if self.driver else None,
            'conductor': self.conductor.to_dict() if self.conductor else None
        }


class MaintenanceRecord(db.Model):
    __tablename__ = 'maintenance_records'
    
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=False)
    maintenance_type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    date = db.Column(db.Date, nullable=False)
    cost = db.Column(db.Float)
    status = db.Column(db.String(20), default='completed')
    
    # Relationship
    bus = db.relationship('Bus', back_populates='maintenance_records')
    
    def to_dict(self):
        return {
            'id': self.id,
            'bus_id': self.bus_id,
            'maintenance_type': self.maintenance_type,
            'description': self.description,
            'date': self.date.isoformat() if self.date else None,
            'cost': self.cost,
            'status': self.status
        }


class ComfortMetric(db.Model):
    __tablename__ = 'comfort_metrics'
    
    id = db.Column(db.Integer, primary_key=True)
    bus_id = db.Column(db.Integer, db.ForeignKey('buses.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    noise_level = db.Column(db.Float)
    cleanliness_rating = db.Column(db.Integer)
    passenger_count = db.Column(db.Integer)
    
    # Relationship
    bus = db.relationship('Bus', back_populates='comfort_metrics')
    
    def to_dict(self):
        return {
            'id': self.id,
            'bus_id': self.bus_id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'noise_level': self.noise_level,
            'cleanliness_rating': self.cleanliness_rating,
            'passenger_count': self.passenger_count
        }


# API Routes

# Buses
@app.route('/api/buses', methods=['GET'])
def get_buses():
    buses = Bus.query.all()
    return jsonify([bus.to_dict() for bus in buses])

@app.route('/api/buses/<int:id>', methods=['GET'])
def get_bus(id):
    bus = Bus.query.get_or_404(id)
    return jsonify(bus.to_dict())

@app.route('/api/buses', methods=['POST'])
def create_bus():
    data = request.json
    bus = Bus(
        registration_number=data['registration_number'],
        bus_type=data['bus_type'],
        puc_expiry=datetime.strptime(data['puc_expiry'], '%Y-%m-%d').date() if data.get('puc_expiry') else None,
        fitness_expiry=datetime.strptime(data['fitness_expiry'], '%Y-%m-%d').date() if data.get('fitness_expiry') else None,
        driver_id=data.get('driver_id'),
        conductor_id=data.get('conductor_id')
    )
    db.session.add(bus)
    db.session.commit()
    return jsonify(bus.to_dict()), 201

@app.route('/api/buses/<int:id>', methods=['PUT'])
def update_bus(id):
    bus = Bus.query.get_or_404(id)
    data = request.json
    
    bus.registration_number = data.get('registration_number', bus.registration_number)
    bus.bus_type = data.get('bus_type', bus.bus_type)
    if data.get('puc_expiry'):
        bus.puc_expiry = datetime.strptime(data['puc_expiry'], '%Y-%m-%d').date()
    if data.get('fitness_expiry'):
        bus.fitness_expiry = datetime.strptime(data['fitness_expiry'], '%Y-%m-%d').date()
    bus.driver_id = data.get('driver_id', bus.driver_id)
    bus.conductor_id = data.get('conductor_id', bus.conductor_id)
    bus.status = data.get('status', bus.status)
    
    db.session.commit()
    return jsonify(bus.to_dict())

@app.route('/api/buses/<int:id>', methods=['DELETE'])
def delete_bus(id):
    bus = Bus.query.get_or_404(id)
    db.session.delete(bus)
    db.session.commit()
    return '', 204

# Drivers
@app.route('/api/drivers', methods=['GET'])
def get_drivers():
    drivers = Driver.query.all()
    return jsonify([driver.to_dict() for driver in drivers])

@app.route('/api/drivers', methods=['POST'])
def create_driver():
    data = request.json
    driver = Driver(
        name=data['name'],
        license_number=data['license_number'],
        phone=data.get('phone'),
        email=data.get('email'),
        experience_years=data.get('experience_years'),
        join_date=datetime.strptime(data['join_date'], '%Y-%m-%d').date() if data.get('join_date') else None
    )
    db.session.add(driver)
    db.session.commit()
    return jsonify(driver.to_dict()), 201

# Conductors
@app.route('/api/conductors', methods=['GET'])
def get_conductors():
    conductors = Conductor.query.all()
    return jsonify([conductor.to_dict() for conductor in conductors])

@app.route('/api/conductors', methods=['POST'])
def create_conductor():
    data = request.json
    conductor = Conductor(
        name=data['name'],
        employee_id=data['employee_id'],
        phone=data.get('phone'),
        email=data.get('email'),
        join_date=datetime.strptime(data['join_date'], '%Y-%m-%d').date() if data.get('join_date') else None
    )
    db.session.add(conductor)
    db.session.commit()
    return jsonify(conductor.to_dict()), 201

# Maintenance Records
@app.route('/api/maintenance', methods=['GET'])
def get_maintenance_records():
    records = MaintenanceRecord.query.all()
    return jsonify([record.to_dict() for record in records])

@app.route('/api/maintenance', methods=['POST'])
def create_maintenance_record():
    data = request.json
    record = MaintenanceRecord(
        bus_id=data['bus_id'],
        maintenance_type=data['maintenance_type'],
        description=data.get('description'),
        date=datetime.strptime(data['date'], '%Y-%m-%d').date(),
        cost=data.get('cost'),
        status=data.get('status', 'completed')
    )
    db.session.add(record)
    db.session.commit()
    return jsonify(record.to_dict()), 201

# Comfort Metrics
@app.route('/api/comfort-metrics', methods=['GET'])
def get_comfort_metrics():
    bus_id = request.args.get('bus_id')
    if bus_id:
        metrics = ComfortMetric.query.filter_by(bus_id=bus_id).all()
    else:
        metrics = ComfortMetric.query.all()
    return jsonify([metric.to_dict() for metric in metrics])

@app.route('/api/comfort-metrics', methods=['POST'])
def create_comfort_metric():
    data = request.json
    metric = ComfortMetric(
        bus_id=data['bus_id'],
        temperature=data.get('temperature'),
        humidity=data.get('humidity'),
        noise_level=data.get('noise_level'),
        cleanliness_rating=data.get('cleanliness_rating'),
        passenger_count=data.get('passenger_count')
    )
    db.session.add(metric)
    db.session.commit()
    return jsonify(metric.to_dict()), 201


# Initialize database with sample data
def init_db():
    with app.app_context():
        db.create_all()
        
        # Check if data already exists
        if Bus.query.first() is None:
            # Create sample drivers
            driver1 = Driver(name='John Doe', license_number='DL001', phone='9876543210', 
                           experience_years=5, join_date=datetime(2020, 1, 15).date())
            driver2 = Driver(name='Alice Roy', license_number='DL002', phone='9876543211', 
                           experience_years=8, join_date=datetime(2018, 3, 20).date())
            driver3 = Driver(name='Michael Roy', license_number='DL003', phone='9876543212', 
                           experience_years=6, join_date=datetime(2019, 7, 10).date())
            
            # Create sample conductors
            conductor1 = Conductor(name='Rahul Sharma', employee_id='C001', phone='9876543220', 
                                  join_date=datetime(2020, 2, 1).date())
            conductor2 = Conductor(name='Bob Kumar', employee_id='C002', phone='9876543221', 
                                  join_date=datetime(2019, 5, 15).date())
            conductor3 = Conductor(name='Samir Khan', employee_id='C003', phone='9876543222', 
                                  join_date=datetime(2021, 1, 20).date())
            
            db.session.add_all([driver1, driver2, driver3, conductor1, conductor2, conductor3])
            db.session.commit()
            
            # Create sample buses
            bus1 = Bus(registration_number='7924/DH', bus_type='Tata Marcopolo',
                      puc_expiry=datetime(2025, 11, 12).date(),
                      fitness_expiry=datetime(2026, 1, 20).date(),
                      driver_id=driver1.id, conductor_id=conductor1.id)
            
            bus2 = Bus(registration_number='7901/XY', bus_type='Volvo 9700',
                      puc_expiry=datetime(2025, 11, 18).date(),
                      fitness_expiry=datetime(2026, 1, 25).date(),
                      driver_id=driver2.id, conductor_id=conductor2.id)
            
            bus3 = Bus(registration_number='7855/AB', bus_type='Ashok Leyland',
                      puc_expiry=datetime(2025, 11, 20).date(),
                      fitness_expiry=datetime(2026, 1, 28).date(),
                      driver_id=driver3.id, conductor_id=conductor3.id)
            
            db.session.add_all([bus1, bus2, bus3])
            db.session.commit()
            
            print("Database initialized with sample data!")


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)