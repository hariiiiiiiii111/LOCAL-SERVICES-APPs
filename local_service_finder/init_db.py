import os
from werkzeug.security import generate_password_hash
from db import init_db, get_db_connection

def populate_demo_data():
    conn = get_db_connection()
    
    print("Populating demo data...")
    
    # Add Providers
    users = [
        ('John Doe', 'john@example.com', 'password123', 'provider'),
        ('Jane Smith', 'jane@example.com', 'password123', 'provider'),
        ('Mike Johnson', 'mike@example.com', 'password123', 'provider'),
        ('Alice Brown', 'alice@example.com', 'password123', 'user'),
        ('Bob Wilson', 'bob@example.com', 'password123', 'user')
    ]
    
    for name, email, pwd, role in users:
        conn.execute('INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)', 
                     (name, email, generate_password_hash(pwd), role))
    
    # Add Services
    services = [
        (1, 'QuickFix Plumbing', 'Plumber', 'New York', 'Professional plumbing services. Available 24/7 for emergencies. We handle everything from leaky faucets to complete pipe replacements.', '$80 - $120 / hr', '555-0101', 'https://images.unsplash.com/photo-1607472586893-edb57cbceb42?auto=format&fit=crop&q=80&w=800'),
        (1, 'John\'s Electricals', 'Electrician', 'New York', 'Licensed electrician for residential and commercial projects. Panel upgrades, wiring, and smart home installations.', '$90 - $150 / hr', '555-0102', 'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?auto=format&fit=crop&q=80&w=800'),
        (2, 'Elite Cleaning Co.', 'Cleaner', 'San Francisco', 'Deep cleaning, regular house keeping, and office cleaning. Eco-friendly products used.', '$40 - $60 / hr', '555-0201', 'https://images.unsplash.com/photo-1581578731548-c64695cc6952?auto=format&fit=crop&q=80&w=800'),
        (3, 'Tech Wizards IT', 'IT Support', 'Chicago', 'Computer repair, network setup, and virus removal. Remote and on-site support available.', '$70 - $100 / hr', '555-0301', 'https://images.unsplash.com/photo-1531482615713-2afd69097998?auto=format&fit=crop&q=80&w=800'),
        (2, 'A+ Math Tutoring', 'Tutor', 'Online', 'Expert math tutor for high school and college students. Calculus, Algebra, and SAT prep.', '$35 - $50 / hr', '555-0202', 'https://images.unsplash.com/photo-1434030216411-0b793f4b4173?auto=format&fit=crop&q=80&w=800'),
        (3, 'Mike\'s Auto Repair', 'Mechanic', 'Chicago', 'Full service auto repair and maintenance. Brakes, engine diagnostics, oil changes and more.', '$100 - $200 / hr', '555-0302', 'https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&q=80&w=800')
    ]
    
    for provider_id, name, cat, loc, desc, price, phone, img in services:
        conn.execute('''
            INSERT INTO services (provider_id, service_name, category, location, description, price_range, contact_number, image) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (provider_id, name, cat, loc, desc, price, phone, img))
        
    # Add Reviews
    reviews = [
        (1, 4, 5, 'Fast and reliable. Fixed my leak in 30 minutes.'),
        (1, 5, 4, 'Good service, slightly expensive.'),
        (3, 4, 5, 'My house has never looked so clean! Highly recommend.'),
        (4, 5, 5, 'Saved my laptop from a nasty virus. Thanks Mike!'),
        (2, 4, 1, 'Never showed up to the appointment.'),
        (6, 4, 4, 'Quick oil change, no upsells. Will come back.'),
        (5, 5, 5, 'Helped my daughter pass calculus!')
    ]
    
    for service_id, user_id, rating, text in reviews:
        conn.execute('INSERT INTO reviews (service_id, user_id, rating, review_text) VALUES (?, ?, ?, ?)',
                     (service_id, user_id, rating, text))
                     
    conn.commit()
    conn.close()
    print("Demo data populated successfully!")

if __name__ == '__main__':
    print("Initializing database...")
    init_db()
    print("Database initialized successfully!")
    populate_demo_data()
