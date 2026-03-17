from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename
from database import get_db_connection, init_db

app = Flask(__name__)
app.secret_key = 'mgm_fest_secret_2026'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Ensure upload and static/uploads folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize DB on start
init_db()

@app.template_filter('format_date')
def format_date(value, format='%B %d, %Y'):
    if not value:
        return ""
    try:
        # Standardize format (handle 'T' from datetime-local input)
        clean_value = value.replace('T', ' ')
        # Try different possible formats
        for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
            try:
                date_obj = datetime.strptime(clean_value, fmt)
                return date_obj.strftime(format)
            except ValueError:
                continue
        return value
    except Exception:
        return value

# Sample data injection if empty
def inject_sample_data():
    conn = get_db_connection()
    db = conn.cursor()
    
    # Check if events exist
    events = db.execute('SELECT id FROM Events LIMIT 1').fetchone()
    if not events:
        # Technical Event
        db.execute('''INSERT INTO Events (title, category, description, date, venue, coordinator_name, coordinator_phone, image)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                   ('TechNexus Hackathon', 'Technical', 'A 24-hour coding marathon to solve real-world industry problems.', '2026-04-15 09:00', 'MGM CS Lab 1', 'Prof. R. Sharma', '9876543210', 'hackathon.jpg'))
        
        # Cultural Event
        db.execute('''INSERT INTO Events (title, category, description, date, venue, coordinator_name, coordinator_phone, image)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                   ('Verve - Dance Show', 'Cultural', 'Annual inter-college dance competition featuring various styles.', '2026-04-16 18:00', 'MGM Auditorium', 'Dr. S. Patil', '9123456789', 'fest1.jpg'))

        # Sports Event
        db.execute('''INSERT INTO Events (title, category, description, date, venue, coordinator_name, coordinator_phone, image)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                   ('MGM Sports Meet', 'Sports', 'Inter-departmental cricket and football tournament.', '2026-04-12 08:00', 'College Ground', 'Coach V. Singh', '9988776655', 'default_event.jpg'))
        
        db.execute('''INSERT INTO Achievements (title, description, image)
                   VALUES (?, ?, ?)''',
                   ('National Hackathon Winners', 'MGM students secured 1st place in the Smart India Hackathon 2025.', 'hero.png'))
        
        db.execute('''INSERT INTO Gallery (image, caption)
                   VALUES (?, ?)''',
                   ('fest1.jpg', 'Glimpse of last year cultural evening'))
        
        # History Data (Including Pass-out)
        db.execute('''INSERT INTO ParticipationHistory (student_name, event_name, year, result)
                   VALUES (?, ?, ?, ?)''',
                   ('Amit Deshmukh', 'Coding Blitz 2024', '2024', 'Winner'))
        db.execute('''INSERT INTO ParticipationHistory (student_name, event_name, year, result)
                   VALUES (?, ?, ?, ?)''',
                   ('Sneha Rao', 'Inter-College Sports 2023', '2023 (Pass-out)', 'Runner Up'))
        db.execute('''INSERT INTO ParticipationHistory (student_name, event_name, year, result)
                   VALUES (?, ?, ?, ?)''',
                   ('Rahul Karan', 'TechVantage 2024', '2024', 'Participant'))
        
        conn.commit()
    conn.close()

inject_sample_data()

@app.route('/')
def index():
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM Events ORDER BY date ASC LIMIT 3').fetchall()
    achievements = conn.execute('SELECT * FROM Achievements LIMIT 3').fetchall()
    gallery = conn.execute('SELECT * FROM Gallery LIMIT 6').fetchall()
    conn.close()
    return render_template('index.html', events=events, achievements=achievements, gallery=gallery)

@app.route('/events')
def events():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    
    conn = get_db_connection()
    sql = 'SELECT * FROM Events WHERE 1=1'
    params = []
    
    if query:
        sql += ' AND (title LIKE ? OR description LIKE ?)'
        params.extend([f'%{query}%', f'%{query}%'])
    
    if category:
        sql += ' AND category = ?'
        params.append(category)
        
    events = conn.execute(sql, params).fetchall()
    conn.close()
    return render_template('events.html', events=events, selected_category=category, search_query=query)

@app.route('/event/<int:id>')
def event_details(id):
    conn = get_db_connection()
    event = conn.execute('SELECT * FROM Events WHERE id = ?', (id,)).fetchone()
    conn.close()
    if event is None:
        return "Event not found", 404
    return render_template('event_details.html', event=event)

@app.route('/register/<int:event_id>', methods=['GET', 'POST'])
def register(event_id):
    conn = get_db_connection()
    event = conn.execute('SELECT * FROM Events WHERE id = ?', (event_id,)).fetchone()
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        dept = request.form['department']
        year = request.form['year']
        
        # Insert student if not exists
        student = conn.execute('SELECT id FROM Students WHERE email = ?', (email,)).fetchone()
        if student:
            student_id = student['id']
        else:
            cur = conn.cursor()
            cur.execute('INSERT INTO Students (name, email, phone, department, year) VALUES (?, ?, ?, ?, ?)',
                        (name, email, phone, dept, year))
            student_id = cur.lastrowid
            
        # Register for event
        existing = conn.execute('SELECT id FROM Registrations WHERE student_id = ? AND event_id = ?',
                               (student_id, event_id)).fetchone()
        if existing:
            flash('You are already registered for this event!', 'warning')
        else:
            conn.execute('INSERT INTO Registrations (student_id, event_id) VALUES (?, ?)',
                        (student_id, event_id))
            conn.commit()
            flash('Successfully registered!', 'success')
            
        conn.close()
        return redirect(url_for('event_details', id=event_id))
        
    conn.close()
    return render_template('register.html', event=event)

@app.route('/admin')
def admin():
    conn = get_db_connection()
    # Statistics
    total_events = conn.execute('SELECT COUNT(*) FROM Events').fetchone()[0]
    total_registrations = conn.execute('SELECT COUNT(*) FROM Registrations').fetchone()[0]
    
    # Registrations per event
    event_stats = conn.execute('''
        SELECT Events.id, Events.title, Events.venue, COUNT(Registrations.id) as count 
        FROM Events 
        LEFT JOIN Registrations ON Events.id = Registrations.event_id 
        GROUP BY Events.id
    ''').fetchall()
    
    # Popular events
    popular_events = conn.execute('''
        SELECT Events.title, COUNT(Registrations.id) as count 
        FROM Events 
        JOIN Registrations ON Events.id = Registrations.event_id 
        GROUP BY Events.id 
        ORDER BY count DESC LIMIT 5
    ''').fetchall()

    registrations = conn.execute('''
        SELECT Registrations.*, Students.name, Students.email, Events.title as event_title 
        FROM Registrations 
        JOIN Students ON Registrations.student_id = Students.id 
        JOIN Events ON Registrations.event_id = Events.id
    ''').fetchall()
    
    history = conn.execute('SELECT * FROM ParticipationHistory').fetchall()
    events = conn.execute('SELECT * FROM Events').fetchall()
    
    conn.close()
    return render_template('admin.html', 
                          total_events=total_events, 
                          total_reg=total_registrations, 
                          event_stats=event_stats,
                          popular_events=popular_events,
                          registrations=registrations,
                          history=history,
                          events=events)

@app.route('/admin/add_event', methods=['POST'])
def add_event():
    title = request.form['title']
    cat = request.form['category']
    desc = request.form['description']
    date = request.form['date']
    venue = request.form['venue']
    coord_name = request.form['coordinator_name']
    coord_phone = request.form['coordinator_phone']
    
    file = request.files.get('image')
    filename = 'default_event.jpg'
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
    conn = get_db_connection()
    conn.execute('''INSERT INTO Events (title, category, description, date, venue, coordinator_name, coordinator_phone, image)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                 (title, cat, desc, date, venue, coord_name, coord_phone, filename))
    conn.commit()
    conn.close()
    return redirect(url_for('admin'))

@app.route('/admin/edit_event/<int:id>', methods=['GET', 'POST'])
def edit_event(id):
    conn = get_db_connection()
    if request.method == 'POST':
        title = request.form['title']
        cat = request.form['category']
        desc = request.form['description']
        date = request.form['date']
        venue = request.form['venue']
        coord_name = request.form['coordinator_name']
        coord_phone = request.form['coordinator_phone']
        
        file = request.files.get('image')
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            conn.execute('''UPDATE Events SET title=?, category=?, description=?, date=?, venue=?, coordinator_name=?, coordinator_phone=?, image=?
                         WHERE id=?''', (title, cat, desc, date, venue, coord_name, coord_phone, filename, id))
        else:
            conn.execute('''UPDATE Events SET title=?, category=?, description=?, date=?, venue=?, coordinator_name=?, coordinator_phone=?
                         WHERE id=?''', (title, cat, desc, date, venue, coord_name, coord_phone, id))
        
        conn.commit()
        conn.close()
        flash('Event updated successfully!', 'success')
        return redirect(url_for('admin'))
        
    event = conn.execute('SELECT * FROM Events WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit_event.html', event=event)

@app.route('/admin/delete_event/<int:id>')
def delete_event(id):
    conn = get_db_connection()
    # First delete registrations for this event to maintain integrity
    conn.execute('DELETE FROM Registrations WHERE event_id = ?', (id,))
    # Then delete the event
    conn.execute('DELETE FROM Events WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Event and its registrations deleted successfully.', 'success')
    return redirect(url_for('admin') + '#manage-events')

@app.route('/admin/update_hero', methods=['POST'])
def update_hero():
    file = request.files.get('image')
    if file:
        filename = 'college_campus.jpg' # Use the name used in index.html
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        flash('Hero banner updated successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/update_logo', methods=['POST'])
def update_logo():
    file = request.files.get('image')
    if file:
        filename = 'mgm_logo.png'
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        flash('College logo updated successfully!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/add_gallery', methods=['POST'])
def add_gallery():
    caption = request.form['caption']
    file = request.files.get('image')
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        conn = get_db_connection()
        conn.execute('INSERT INTO Gallery (image, caption) VALUES (?, ?)', (filename, caption))
        conn.commit()
        conn.close()
        flash('Gallery image added!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/add_achievement', methods=['POST'])
def add_achievement():
    title = request.form['title']
    desc = request.form['description']
    file = request.files.get('image')
    filename = 'award_default.jpg'
    if file:
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    
    conn = get_db_connection()
    conn.execute('INSERT INTO Achievements (title, description, image) VALUES (?, ?, ?)', (title, desc, filename))
    conn.commit()
    conn.close()
    flash('Achievement added!', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/export_registrations')
def export_registrations():
    import csv
    from io import StringIO
    from flask import Response

    conn = get_db_connection()
    regs = conn.execute('''
        SELECT Students.name, Students.email, Students.phone, Students.department, Students.year, Events.title 
        FROM Registrations 
        JOIN Students ON Registrations.student_id = Students.id 
        JOIN Events ON Registrations.event_id = Events.id
    ''').fetchall()
    conn.close()

    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['Name', 'Email', 'Phone', 'Department', 'Year', 'Event'])
    for r in regs:
        cw.writerow([r['name'], r['email'], r['phone'], r['department'], r['year'], r['title']])

    output = Response(si.getvalue(), mimetype='text/csv')
    output.headers["Content-Disposition"] = "attachment; filename=registrations.csv"
    return output

@app.route('/admin/add_history', methods=['POST'])
def add_history():
    name = request.form['student_name']
    event = request.form['event_name']
    year = request.form['year']
    result = request.form['result']
    
    conn = get_db_connection()
    conn.execute('INSERT INTO ParticipationHistory (student_name, event_name, year, result) VALUES (?, ?, ?, ?)',
                (name, event, year, result))
    conn.commit()
    conn.close()
    flash('History record added!', 'success')
    return redirect(url_for('admin'))

@app.route('/gallery')
def gallery():
    conn = get_db_connection()
    images = conn.execute('SELECT * FROM Gallery').fetchall()
    conn.close()
    return render_template('gallery.html', images=images)

@app.route('/achievements')
def achievements():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM Achievements').fetchall()
    conn.close()
    return render_template('achievements.html', achievements=items)

@app.route('/schedule')
def schedule():
    conn = get_db_connection()
    events = conn.execute('SELECT * FROM Events ORDER BY date ASC').fetchall()
    conn.close()
    return render_template('schedule.html', events=events)

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    app.run(debug=True)
