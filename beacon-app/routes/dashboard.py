"""
Dashboard Blueprint: Web interface routes

Provides CRUD operations for students, gateways, live monitoring, and reports.
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime, timedelta
from database import SessionLocal
from models import Student, Gateway, BeaconLog
from sqlalchemy import func, and_, desc
import logging

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/')
logger = logging.getLogger(__name__)


# ============================================================================
# Home / Summary
# ============================================================================

@dashboard_bp.route('/')
def home():
    """Home page with summary statistics"""
    db = SessionLocal()
    try:
        active_students = db.query(func.count(Student.id)).filter(Student.active == True).scalar()
        gateway_count = db.query(func.count(Gateway.id)).scalar()
        today = datetime.utcnow().date()
        logs_today = db.query(func.count(BeaconLog.id)).filter(
            func.date(BeaconLog.timestamp) == today
        ).scalar()
        
        return render_template('home.html',
            active_students=active_students or 0,
            gateway_count=gateway_count or 0,
            logs_today=logs_today or 0
        )
    finally:
        db.close()


# ============================================================================
# Student Management
# ============================================================================

@dashboard_bp.route('/students')
def students_list():
    """List all students"""
    db = SessionLocal()
    try:
        students = db.query(Student).order_by(Student.student_name).all()
        return render_template('students/list.html', students=students)
    finally:
        db.close()


@dashboard_bp.route('/students/add', methods=['GET', 'POST'])
def student_add():
    """Add new student"""
    if request.method == 'POST':
        db = SessionLocal()
        try:
            # Check for duplicates
            existing_uuid = db.query(Student).filter(Student.uuid == request.form['uuid']).first()
            if existing_uuid:
                flash('UUID already exists', 'error')
                return redirect(url_for('dashboard.student_add'))
            
            student = Student(
                student_name=request.form['student_name'],
                student_number=request.form['student_number'],
                class_name=request.form['class_name'],
                uuid=request.form['uuid'],
                mac_address=request.form.get('mac_address') or None,
                active=True
            )
            db.add(student)
            db.commit()
            flash(f'Student {student.student_name} added', 'success')
            return redirect(url_for('dashboard.students_list'))
        except Exception as e:
            logger.error(f"Error adding student: {e}")
            flash(f'Error: {str(e)}', 'error')
            db.rollback()
            return redirect(url_for('dashboard.student_add'))
        finally:
            db.close()
    
    return render_template('students/add.html')


@dashboard_bp.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
def student_edit(student_id):
    """Edit student"""
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            flash('Student not found', 'error')
            return redirect(url_for('dashboard.students_list'))
        
        if request.method == 'POST':
            student.student_name = request.form['student_name']
            student.student_number = request.form['student_number']
            student.class_name = request.form['class_name']
            student.mac_address = request.form.get('mac_address') or None
            db.commit()
            flash(f'Student {student.student_name} updated', 'success')
            return redirect(url_for('dashboard.students_list'))
        
        return render_template('students/edit.html', student=student)
    finally:
        db.close()


@dashboard_bp.route('/students/<int:student_id>/toggle', methods=['POST'])
def student_toggle(student_id):
    """Toggle student active status"""
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            flash('Student not found', 'error')
            return redirect(url_for('dashboard.students_list'))
        
        student.active = not student.active
        db.commit()
        status = 'activated' if student.active else 'deactivated'
        flash(f'Student {status}', 'success')
        return redirect(url_for('dashboard.students_list'))
    finally:
        db.close()


@dashboard_bp.route('/students/<int:student_id>')
def student_profile(student_id):
    """Student profile with recent logs"""
    db = SessionLocal()
    try:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            flash('Student not found', 'error')
            return redirect(url_for('dashboard.students_list'))
        
        # Get recent beacon logs for this student
        recent_logs = db.query(BeaconLog).filter(
            BeaconLog.student_id == student_id
        ).order_by(desc(BeaconLog.timestamp)).limit(50).all()
        
        return render_template('students/profile.html', student=student, recent_logs=recent_logs)
    finally:
        db.close()


# ============================================================================
# Gateway Management
# ============================================================================

@dashboard_bp.route('/gateways')
def gateways_list():
    """List all gateways"""
    db = SessionLocal()
    try:
        gateways = db.query(Gateway).order_by(Gateway.gateway_id).all()
        return render_template('gateways/list.html', gateways=gateways)
    finally:
        db.close()


@dashboard_bp.route('/gateways/add', methods=['GET', 'POST'])
def gateway_add():
    """Add new gateway"""
    if request.method == 'POST':
        db = SessionLocal()
        try:
            # Check for duplicate gateway_id
            existing = db.query(Gateway).filter(Gateway.gateway_id == request.form['gateway_id']).first()
            if existing:
                flash('Gateway ID already exists', 'error')
                return redirect(url_for('dashboard.gateway_add'))
            
            gateway = Gateway(
                gateway_id=request.form['gateway_id'],
                location=request.form['location']
            )
            db.add(gateway)
            db.commit()
            flash(f'Gateway {gateway.gateway_id} added', 'success')
            return redirect(url_for('dashboard.gateways_list'))
        except Exception as e:
            logger.error(f"Error adding gateway: {e}")
            flash(f'Error: {str(e)}', 'error')
            db.rollback()
            return redirect(url_for('dashboard.gateway_add'))
        finally:
            db.close()
    
    return render_template('gateways/add.html')


@dashboard_bp.route('/gateways/<int:gateway_id>/edit', methods=['GET', 'POST'])
def gateway_edit(gateway_id):
    """Edit gateway"""
    db = SessionLocal()
    try:
        gateway = db.query(Gateway).filter(Gateway.id == gateway_id).first()
        if not gateway:
            flash('Gateway not found', 'error')
            return redirect(url_for('dashboard.gateways_list'))
        
        if request.method == 'POST':
            gateway.location = request.form['location']
            db.commit()
            flash(f'Gateway {gateway.gateway_id} updated', 'success')
            return redirect(url_for('dashboard.gateways_list'))
        
        return render_template('gateways/edit.html', gateway=gateway)
    finally:
        db.close()


# ============================================================================
# Live Monitoring
# ============================================================================

@dashboard_bp.route('/live')
def live():
    """Live beacon detection monitoring"""
    db = SessionLocal()
    try:
        # Get last 200 beacon logs with related data
        logs = db.query(
            BeaconLog,
            Student.student_name,
            Student.student_number,
            Student.class_name,
            Gateway.gateway_id,
            Gateway.location
        ).join(Student, BeaconLog.student_id == Student.id)\
         .join(Gateway, BeaconLog.gateway_id == Gateway.id)\
         .order_by(desc(BeaconLog.timestamp))\
         .limit(200)\
         .all()
        
        return render_template('live.html', logs=logs)
    finally:
        db.close()


# ============================================================================
# Reports
# ============================================================================

@dashboard_bp.route('/reports')
def reports():
    """Reports page - select report type and filters"""
    db = SessionLocal()
    try:
        students = db.query(Student).order_by(Student.student_name).all()
        return render_template('reports/index.html', students=students)
    finally:
        db.close()


@dashboard_bp.route('/reports/daily-attendance', methods=['GET', 'POST'])
def report_daily_attendance():
    """Daily attendance report: first detection + count per student for a date"""
    db = SessionLocal()
    try:
        report_date = request.args.get('date') or request.form.get('date')
        
        if not report_date:
            # Default to today
            report_date = datetime.utcnow().date().isoformat()
        
        # Parse date
        try:
            date_obj = datetime.fromisoformat(report_date).date()
        except ValueError:
            flash('Invalid date format', 'error')
            return redirect(url_for('dashboard.reports'))
        
        # Query: for each student, get first detection and count
        query = db.query(
            Student.id,
            Student.student_name,
            Student.student_number,
            Student.class_name,
            func.min(BeaconLog.timestamp).label('first_detection'),
            func.count(BeaconLog.id).label('detection_count'),
            func.group_concat(Gateway.location, ', ').label('locations')
        ).outerjoin(BeaconLog, Student.id == BeaconLog.student_id)\
         .outerjoin(Gateway, BeaconLog.gateway_id == Gateway.id)\
         .filter(
            and_(
                func.date(BeaconLog.timestamp) == date_obj if BeaconLog.timestamp else True,
                Student.active == True
            )
        ).group_by(Student.id)\
         .order_by(Student.student_name)\
         .all()
        
        # Transform results
        attendance = []
        for row in query:
            attendance.append({
                'student_name': row.student_name,
                'student_number': row.student_number,
                'class_name': row.class_name,
                'first_detection': row.first_detection,
                'detection_count': row.detection_count or 0,
                'locations': row.locations or 'No detections'
            })
        
        return render_template('reports/daily_attendance.html',
            report_date=report_date,
            attendance=attendance
        )
    finally:
        db.close()


@dashboard_bp.route('/reports/student-history', methods=['GET', 'POST'])
def report_student_history():
    """Per-student movement history with filtering"""
    db = SessionLocal()
    try:
        student_id = request.args.get('student_id') or request.form.get('student_id')
        start_date = request.args.get('start_date') or request.form.get('start_date')
        end_date = request.args.get('end_date') or request.form.get('end_date')
        
        students = db.query(Student).order_by(Student.student_name).all()
        
        history = []
        if student_id:
            try:
                student_id = int(student_id)
                student = db.query(Student).filter(Student.id == student_id).first()
                
                if student:
                    # Build query
                    query = db.query(
                        BeaconLog,
                        Gateway.gateway_id,
                        Gateway.location
                    ).join(Gateway, BeaconLog.gateway_id == Gateway.id)\
                     .filter(BeaconLog.student_id == student_id)
                    
                    # Apply date filters
                    if start_date:
                        try:
                            start = datetime.fromisoformat(start_date)
                            query = query.filter(BeaconLog.timestamp >= start)
                        except ValueError:
                            pass
                    
                    if end_date:
                        try:
                            end = datetime.fromisoformat(end_date)
                            query = query.filter(BeaconLog.timestamp <= end)
                        except ValueError:
                            pass
                    
                    history = query.order_by(desc(BeaconLog.timestamp)).limit(500).all()
            except ValueError:
                pass
        
        return render_template('reports/student_history.html',
            students=students,
            selected_student_id=student_id,
            start_date=start_date,
            end_date=end_date,
            history=history
        )
    finally:
        db.close()


@dashboard_bp.route('/reports/daily-aggregate', methods=['GET', 'POST'])
def report_daily_aggregate():
    """Daily aggregate report: detections per day"""
    db = SessionLocal()
    try:
        start_date = request.args.get('start_date') or request.form.get('start_date')
        end_date = request.args.get('end_date') or request.form.get('end_date')
        
        if not start_date:
            start_date = (datetime.utcnow() - timedelta(days=7)).date().isoformat()
        if not end_date:
            end_date = datetime.utcnow().date().isoformat()
        
        try:
            start = datetime.fromisoformat(start_date)
            end = datetime.fromisoformat(end_date)
        except ValueError:
            flash('Invalid date format', 'error')
            return redirect(url_for('dashboard.reports'))
        
        # Query: count detections per day
        daily_stats = db.query(
            func.date(BeaconLog.timestamp).label('date'),
            func.count(BeaconLog.id).label('detection_count')
        ).filter(
            and_(
                BeaconLog.timestamp >= start,
                BeaconLog.timestamp <= end
            )
        ).group_by(func.date(BeaconLog.timestamp))\
         .order_by(func.date(BeaconLog.timestamp))\
         .all()
        
        return render_template('reports/daily_aggregate.html',
            start_date=start_date,
            end_date=end_date,
            daily_stats=daily_stats
        )
    finally:
        db.close()
