from flask import jsonify, request
from api import app, token_required
from db import Booking, Manager, User, sessionmaker, engine
from datetime import datetime, timedelta
import jwt

@app.route('/api/bookings', methods=['GET'])
@token_required
def get_bookings():
    """Получение списка всех заявок"""
    session = sessionmaker()(bind=engine)
    bookings = session.query(Booking).all()
    result = []
    for booking in bookings:
        result.append({
            'id': booking.id,
            'restaurant': booking.restaurant,
            'date': booking.booking_date,
            'time': booking.booking_time,
            'guests': booking.guests_count,
            'status': booking.status,
            'manager': booking.manager_name,
            'created_at': booking.created_at.isoformat(),
            'user': {
                'name': booking.user.name,
                'phone': booking.user.phone
            }
        })
    session.close()
    return jsonify(result)

@app.route('/api/bookings/<int:booking_id>', methods=['PUT'])
@token_required
def update_booking(booking_id):
    """Обновление статуса заявки"""
    data = request.get_json()
    session = sessionmaker()(bind=engine)
    booking = session.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        session.close()
        return jsonify({'error': 'Booking not found'}), 404
        
    if 'status' in data:
        booking.status = data['status']
        current_time = datetime.now()
        
        if data['status'] == 'in_progress':
            booking.taken_at = current_time
        elif data['status'] == 'confirmed':
            booking.confirmed_at = current_time
        elif data['status'] == 'rejected':
            booking.rejected_at = current_time
        elif data['status'] == 'completed':
            booking.completed_at = current_time
        elif data['status'] == 'cancelled':
            booking.cancelled_at = current_time
            
    if 'manager_id' in data:
        manager = session.query(Manager).filter(Manager.id == data['manager_id']).first()
        if manager:
            booking.manager_id = manager.id
            booking.manager_name = manager.full_name
            
    session.commit()
    session.close()
    return jsonify({'message': 'Booking updated successfully'})

@app.route('/api/managers', methods=['GET'])
@token_required
def get_managers():
    """Получение списка менеджеров"""
    session = sessionmaker()(bind=engine)
    managers = session.query(Manager).all()
    result = []
    for manager in managers:
        result.append({
            'id': manager.id,
            'name': manager.full_name,
            'is_active': manager.is_active,
            'is_admin': manager.is_admin
        })
    session.close()
    return jsonify(result)

@app.route('/api/statistics', methods=['GET'])
@token_required
def get_statistics():
    """Получение статистики по заявкам"""
    session = sessionmaker()(bind=engine)
    
    # Общее количество заявок
    total_bookings = session.query(Booking).count()
    
    # Заявки по статусам
    status_counts = {}
    for status in ['new', 'in_progress', 'confirmed', 'rejected', 'completed', 'cancelled']:
        count = session.query(Booking).filter(Booking.status == status).count()
        status_counts[status] = count
        
    # Заявки по ресторанам
    restaurant_counts = {}
    restaurants = session.query(Booking.restaurant).distinct().all()
    for restaurant in restaurants:
        count = session.query(Booking).filter(Booking.restaurant == restaurant[0]).count()
        restaurant_counts[restaurant[0]] = count
        
    session.close()
    
    return jsonify({
        'total_bookings': total_bookings,
        'status_counts': status_counts,
        'restaurant_counts': restaurant_counts
    })

@app.route('/api/auth', methods=['POST'])
def login():
    """Аутентификация для CRM"""
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return jsonify({'message': 'Could not verify'}), 401
        
    # Здесь должна быть проверка учетных данных CRM
    # Это пример, замените на реальную проверку
    if auth.username == 'admin' and auth.password == 'password':
        token = jwt.encode({
            'user': auth.username,
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, app.config['SECRET_KEY'])
        return jsonify({'token': token})
        
    return jsonify({'message': 'Invalid credentials'}), 401 