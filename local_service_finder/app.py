import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db_connection

app = Flask(__name__)
# Secure random secret key for sessions
app.secret_key = os.urandom(24)

# ==========================================
# Authentication Routes
# ==========================================

@app.route('/signup', methods=('GET', 'POST'))
def signup():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = 'provider' if request.form.get('is_provider') else 'user'
        
        error = None
        if not name or not email or not password:
            error = 'All fields are required.'
            
        if error is None:
            conn = get_db_connection()
            try:
                conn.execute(
                    'INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)',
                    (name, email, generate_password_hash(password), role)
                )
                conn.commit()
                flash('Signup successful! Please log in.', 'success')
                return redirect(url_for('login'))
            except conn.IntegrityError:
                error = f'Email {email} is already registered.'
            finally:
                conn.close()
                
        flash(error, 'danger')

    return render_template('signup.html')

@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
        conn.close()
        
        error = None
        if user is None:
            error = 'Incorrect email.'
        elif not check_password_hash(user['password'], password):
            error = 'Incorrect password.'
            
        if error is None:
            session.clear()
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['role'] = user['role']
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
            
        flash(error, 'danger')
        
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    user_id = session['user_id']
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    
    services = []
    if user['role'] == 'provider':
        services = conn.execute('''
            SELECT s.*, 
                   COALESCE(AVG(r.rating), 0) as avg_rating,
                   COUNT(r.id) as review_count
            FROM services s
            LEFT JOIN reviews r ON s.id = r.service_id
            WHERE s.provider_id = ?
            GROUP BY s.id
            ORDER BY s.created_at DESC
        ''', (user_id,)).fetchall()
        
    user_reviews = conn.execute('''
        SELECT r.*, s.service_name 
        FROM reviews r 
        JOIN services s ON r.service_id = s.id 
        WHERE r.user_id = ?
    ''', (user_id,)).fetchall()
    
    conn.close()
    return render_template('dashboard.html', user=user, services=services, reviews=user_reviews)

# ==========================================
# Service & Core Routes
# ==========================================

@app.route('/')
def index():
    conn = get_db_connection()
    # Fetch latest services with their average ratings
    services = conn.execute('''
        SELECT s.*, 
               COALESCE(AVG(r.rating), 0) as avg_rating,
               COUNT(r.id) as review_count
        FROM services s
        LEFT JOIN reviews r ON s.id = r.service_id
        GROUP BY s.id
        ORDER BY s.created_at DESC 
        LIMIT 6
    ''').fetchall()
    conn.close()
    return render_template('index.html', services=services)

@app.route('/add_service', methods=('GET', 'POST'))
def add_service():
    if 'user_id' not in session or session.get('role') != 'provider':
        flash('You must be logged in as a provider to add a service.', 'danger')
        return redirect(url_for('login'))

    if request.method == 'POST':
        service_name = request.form['service_name']
        category = request.form['category']
        location = request.form['location']
        contact_number = request.form['contact_number']
        description = request.form['description']
        price_range = request.form['price_range']
        image = request.form['image']

        error = None
        if not service_name or not category or not location or not contact_number or not description:
            error = 'Name, category, location, phone, and description are required!'

        if error is None:
            conn = get_db_connection()
            conn.execute(
                'INSERT INTO services (provider_id, service_name, category, location, contact_number, description, price_range, image) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                (session['user_id'], service_name, category, location, contact_number, description, price_range, image)
            )
            conn.commit()
            conn.close()
            flash('Service added successfully!', 'success')
            return redirect(url_for('dashboard'))
        
        flash(error, 'danger')

    return render_template('add_service.html')

@app.route('/edit_service/<int:service_id>', methods=('GET', 'POST'))
def edit_service(service_id):
    if 'user_id' not in session or session.get('role') != 'provider':
        flash('You must be logged in as a provider to edit a service.', 'danger')
        return redirect(url_for('login'))

    conn = get_db_connection()
    service = conn.execute('SELECT * FROM services WHERE id = ?', (service_id,)).fetchone()

    if service is None or service['provider_id'] != session['user_id']:
        conn.close()
        flash('Unauthorized or service not found.', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        service_name = request.form['service_name']
        category = request.form['category']
        location = request.form['location']
        contact_number = request.form['contact_number']
        description = request.form['description']
        price_range = request.form['price_range']
        image = request.form['image']

        if not service_name or not category or not location or not contact_number or not description:
            flash('Name, category, location, phone, and description are required!', 'danger')
        else:
            conn.execute(
                '''UPDATE services SET service_name = ?, category = ?, location = ?, contact_number = ?, description = ?, price_range = ?, image = ?
                   WHERE id = ?''',
                (service_name, category, location, contact_number, description, price_range, image, service_id)
            )
            conn.commit()
            conn.close()
            flash('Service updated successfully!', 'success')
            return redirect(url_for('dashboard'))

    conn.close()
    return render_template('edit_service.html', service=service)

@app.route('/delete_service/<int:service_id>', methods=('POST',))
def delete_service(service_id):
    if 'user_id' not in session or session.get('role') != 'provider':
        flash('You must be logged in as a provider to delete a service.', 'danger')
        return redirect(url_for('login'))

    conn = get_db_connection()
    service = conn.execute('SELECT * FROM services WHERE id = ?', (service_id,)).fetchone()

    if service is None or service['provider_id'] != session['user_id']:
        flash('Unauthorized or service not found.', 'danger')
    else:
        conn.execute('DELETE FROM services WHERE id = ?', (service_id,))
        conn.commit()
        flash('Service deleted successfully!', 'success')
        
    conn.close()
    return redirect(url_for('dashboard'))


@app.route('/services')
def listings():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    location = request.args.get('location', '')
    sort_by = request.args.get('sort_by', 'newest')

    conn = get_db_connection()
    
    # Base query combining services and avg reviews
    sql = '''
        SELECT s.*, 
               COALESCE(AVG(r.rating), 0) as avg_rating,
               COUNT(r.id) as review_count
        FROM services s
        LEFT JOIN reviews r ON s.id = r.service_id
        WHERE 1=1
    '''
    params = []
    
    if query:
        sql += ' AND (s.service_name LIKE ? OR s.description LIKE ?)'
        params.extend(['%' + query + '%', '%' + query + '%'])
    if category:
        sql += ' AND s.category LIKE ?'
        params.append('%' + category + '%')
    if location:
        sql += ' AND s.location LIKE ?'
        params.append('%' + location + '%')
        
    sql += ' GROUP BY s.id '
    
    if sort_by == 'rating':
        sql += ' ORDER BY avg_rating DESC, s.created_at DESC'
    elif sort_by == 'price_low':
        sql += ' ORDER BY s.price_range ASC, s.created_at DESC'
    elif sort_by == 'price_high':
        sql += ' ORDER BY s.price_range DESC, s.created_at DESC'
    else: # newest
        sql += ' ORDER BY s.created_at DESC'
    
    services = conn.execute(sql, params).fetchall()
    conn.close()
    
    return render_template('listings.html', services=services, q=query, category=category, location=location, sort_by=sort_by)

@app.route('/service/<int:service_id>', methods=('GET', 'POST'))
def service_details(service_id):
    conn = get_db_connection()
    
    if request.method == 'POST':
        if 'user_id' not in session:
            flash('You must be logged in to leave a review.', 'danger')
            return redirect(url_for('login'))
            
        rating = int(request.form['rating'])
        review_text = request.form['review_text']
        
        conn.execute(
            'INSERT INTO reviews (service_id, user_id, rating, review_text) VALUES (?, ?, ?, ?)',
            (service_id, session['user_id'], rating, review_text)
        )
        conn.commit()
        flash('Review submitted successfully!', 'success')
        return redirect(url_for('service_details', service_id=service_id))

    service = conn.execute('''
        SELECT s.*, u.name as provider_name 
        FROM services s 
        JOIN users u ON s.provider_id = u.id 
        WHERE s.id = ?
    ''', (service_id,)).fetchone()
    
    if service is None:
        conn.close()
        return "Service not found", 404
        
    reviews = conn.execute('''
        SELECT r.*, u.name as reviewer_name 
        FROM reviews r 
        JOIN users u ON r.user_id = u.id 
        WHERE r.service_id = ? 
        ORDER BY r.created_at DESC
    ''', (service_id,)).fetchall()
    
    avg_rating = 0.0
    if reviews:
        avg_v = sum([r['rating'] for r in reviews]) / len(reviews)
        avg_rating = float(f"{avg_v:.1f}")
        
    conn.close()
    
    return render_template('service_details.html', service=service, reviews=reviews, avg_rating=avg_rating)

@app.route('/profile/<int:user_id>')
def profile(user_id):
    conn = get_db_connection()
    user = conn.execute('SELECT id, name, email, role, created_at FROM users WHERE id = ?', (user_id,)).fetchone()
    
    if user is None:
        conn.close()
        return "User not found", 404
        
    services = []
    if user['role'] == 'provider':
        services = conn.execute('''
            SELECT s.*, 
                   COALESCE(AVG(r.rating), 0) as avg_rating,
                   COUNT(r.id) as review_count
            FROM services s
            LEFT JOIN reviews r ON s.id = r.service_id
            WHERE s.provider_id = ?
            GROUP BY s.id
            ORDER BY s.created_at DESC
        ''', (user_id,)).fetchall()
        
    conn.close()
    return render_template('profile.html', profile_user=user, services=services)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
