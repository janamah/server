"""
API Blueprint: Beacon event ingestion endpoint

Handles POST requests from ESP32 gateways with beacon detection data.
Validates input and stores in database.
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
from database import SessionLocal
from models import Student, Gateway, BeaconLog
import logging

api_bp = Blueprint('api', __name__, url_prefix='/api')
logger = logging.getLogger(__name__)


@api_bp.route('/beacon-event', methods=['POST'])
def beacon_event():
    """
    Receive beacon detection event from ESP32 gateway.
    
    Expected JSON payload:
    {
        "mac_address": "AA:BB:CC:DD:EE:FF",
        "uuid": "123e4567-e89b-12d3-a456-426614174000",
        "gateway_id": "GATEWAY_DOOR_1",
        "rssi": -48,
        "timestamp": "2026-01-19T08:15:30"
    }
    
    Returns:
    - 200 OK: {"ok": true, "log_id": 123}
    - 400 Bad Request: Missing or invalid fields
    - 404 Not Found: Unknown student UUID or gateway_id
    - 409 Conflict: MAC address mismatch
    """
    
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['mac_address', 'uuid', 'gateway_id', 'rssi', 'timestamp']
        for field in required_fields:
            if field not in data:
                return jsonify({'ok': False, 'error': f'Missing field: {field}'}), 400
        
        # Extract and validate types
        mac_address = data.get('mac_address', '').strip()
        uuid = data.get('uuid', '').strip()
        gateway_id = data.get('gateway_id', '').strip()
        rssi = data.get('rssi')
        timestamp_str = data.get('timestamp', '').strip()
        
        # Validate MAC address format (basic check)
        if not mac_address or len(mac_address) < 17:
            return jsonify({'ok': False, 'error': 'Invalid MAC address format'}), 400
        
        # Validate UUID
        if not uuid or len(uuid) < 36:
            return jsonify({'ok': False, 'error': 'Invalid UUID format'}), 400
        
        # Validate RSSI (should be integer)
        if not isinstance(rssi, int):
            try:
                rssi = int(rssi)
            except (ValueError, TypeError):
                return jsonify({'ok': False, 'error': 'RSSI must be an integer'}), 400
        
        # Validate timestamp
        try:
            event_timestamp = datetime.fromisoformat(timestamp_str)
        except (ValueError, TypeError):
            return jsonify({'ok': False, 'error': 'Invalid timestamp format (use ISO 8601)'}), 400
        
        # Get database session
        db = SessionLocal()
        
        try:
            # Resolve student by UUID
            student = db.query(Student).filter(Student.uuid == uuid).first()
            if not student:
                return jsonify({'ok': False, 'error': 'Unknown student UUID'}), 404
            
            # Check if student is active
            if not student.active:
                return jsonify({'ok': False, 'error': 'Student is not active'}), 400
            
            # Validate MAC address if student has one stored
            if student.mac_address and student.mac_address != mac_address:
                return jsonify({'ok': False, 'error': 'MAC address mismatch'}), 409
            
            # Resolve gateway by gateway_id
            gateway = db.query(Gateway).filter(Gateway.gateway_id == gateway_id).first()
            if not gateway:
                return jsonify({'ok': False, 'error': 'Unknown gateway_id'}), 404
            
            # Create beacon log entry
            beacon_log = BeaconLog(
                student_id=student.id,
                gateway_id=gateway.id,
                rssi=rssi,
                timestamp=event_timestamp
            )
            
            db.add(beacon_log)
            db.commit()
            
            logger.info(f"Beacon logged: student={student.student_number}, gateway={gateway_id}, rssi={rssi}")
            
            return jsonify({'ok': True, 'log_id': beacon_log.id}), 200
        
        finally:
            db.close()
    
    except Exception as e:
        logger.error(f"Error processing beacon event: {e}")
        return jsonify({'ok': False, 'error': 'Internal server error'}), 500
