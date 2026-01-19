"""
SQLAlchemy ORM models for Beacon Detection System

Models:
- Student: Student records with UUID and MAC address
- Gateway: ESP32 gateway definitions
- BeaconLog: Recorded beacon detection events
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Student(Base):
    """
    Student model
    
    Stores student information and identification details for tracking via beacons.
    
    Attributes:
        id: Primary key
        student_name: Full name of student
        student_number: Unique student ID/number
        class_name: Class/cohort designation
        uuid: Unique beacon UUID (UNIQUE)
        mac_address: MAC address of student's beacon device (UNIQUE, optional)
        active: Whether student is active/tracked
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = 'students'
    
    id = Column(Integer, primary_key=True)
    student_name = Column(String(255), nullable=False)
    student_number = Column(String(100), nullable=False)
    class_name = Column(String(100), nullable=False)  # Called 'class' in spec, but use class_name in code
    uuid = Column(String(36), unique=True, nullable=False, index=True)
    mac_address = Column(String(17), unique=True, nullable=True)  # AA:BB:CC:DD:EE:FF format
    active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    beacon_logs = relationship('BeaconLog', back_populates='student', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Student {self.student_number}: {self.student_name}>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'student_name': self.student_name,
            'student_number': self.student_number,
            'class_name': self.class_name,
            'uuid': self.uuid,
            'mac_address': self.mac_address,
            'active': self.active,
        }


class Gateway(Base):
    """
    Gateway model
    
    Represents ESP32 beacon gateways that detect beacon signals.
    
    Attributes:
        id: Primary key
        gateway_id: Unique gateway identifier (e.g., GATEWAY_DOOR_1)
        location: Physical location of gateway
        created_at: Record creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = 'gateways'
    
    id = Column(Integer, primary_key=True)
    gateway_id = Column(String(100), unique=True, nullable=False, index=True)
    location = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    beacon_logs = relationship('BeaconLog', back_populates='gateway', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f"<Gateway {self.gateway_id}: {self.location}>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'gateway_id': self.gateway_id,
            'location': self.location,
        }


class BeaconLog(Base):
    """
    Beacon Log model
    
    Records detected beacon events from gateways.
    
    Attributes:
        id: Primary key
        student_id: Foreign key to Student
        gateway_id: Foreign key to Gateway
        rssi: Signal strength (Received Signal Strength Indicator)
        timestamp: When beacon was detected
        created_at: When record was inserted
    """
    __tablename__ = 'beacon_logs'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id'), nullable=False, index=True)
    gateway_id = Column(Integer, ForeignKey('gateways.id'), nullable=False, index=True)
    rssi = Column(Integer, nullable=False)  # Signal strength (-100 to 0 typical)
    timestamp = Column(DateTime, nullable=False, index=True)  # When event was detected
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('idx_student_timestamp', 'student_id', 'timestamp'),
        Index('idx_gateway_timestamp', 'gateway_id', 'timestamp'),
        Index('idx_timestamp', 'timestamp'),
    )
    
    # Relationships
    student = relationship('Student', back_populates='beacon_logs')
    gateway = relationship('Gateway', back_populates='beacon_logs')
    
    def __repr__(self):
        return f"<BeaconLog student_id={self.student_id} gateway_id={self.gateway_id} rssi={self.rssi}>"
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'student_id': self.student_id,
            'gateway_id': self.gateway_id,
            'rssi': self.rssi,
            'timestamp': self.timestamp.isoformat(),
        }
