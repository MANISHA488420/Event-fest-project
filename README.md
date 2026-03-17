# College Fest and Event Automation System - MGM CCSIT

A full-stack web application designed for automating college fests, allowing students to register for events and admins to manage the entire process.

## 🚀 Features
- **Modern UI**: Styled with MGM CCSIT colors (#674CAE) and Tailwind CSS.
- **Hero Section**: Includes a dynamic event countdown timer.
- **Events Module**: Category-based filtering (Technical, Cultural, Sports, Workshops).
- **Registration**: Built-in student registration form with SQLite persistence.
- **Admin Panel**: Dashboard to add/manage events and view student registrations.
- **Gallery & Achievements**: Showcasing past highlights and student awards.
- **Timeline Schedule**: Day-wise view of all fest activities.
- **Responsive**: Mobile-friendly design.

## 🛠️ Technology Stack
- **Frontend**: HTML5, CSS3, JavaScript, Tailwind CSS.
- **Backend**: Python (Flask).
- **Database**: SQLite (SQLAlchemy ORM).
- **Icons**: FontAwesome.

## 📁 Project Structure
```text
/college_fest
├── app.py              # Flask app logic & routing
├── models.py           # Database schema & models
├── static/
│   ├── css/style.css   # Custom animations & styles
│   ├── js/main.js      # Frontend interactions
│   └── uploads/        # Event & gallery images
└── templates/          # HTML templates (Jinja2)
```

## 🔧 Installation & Setup

1. **Install Python**: Make sure Python 3.x is installed.
2. **Install Dependencies**:
   ```bash
   pip install flask flask-sqlalchemy
   ```
3. **Run the Application**:
   ```bash
   python app.py
   ```
4. **Access the Website**:
   Open your browser and go to `http://127.0.0.1:5000`

## 📝 Usage Notes
- **Admin Access**: Navigate to `/admin` to add new events.
- **Images**: Place your event and gallery images in the `static/uploads/` folder. The system uses placeholders if images are missing.
- **Database**: The `database.db` file is created automatically on the first run.

---
*Created as a project for MGM CCSIT Event Management.*
