"""
Safe Database Initialization for Render with MySQL Support
Handles both PostgreSQL and MySQL with graceful fallbacks
"""
import os
from app import app, db, User
from werkzeug.security import generate_password_hash

def init_db_safe():
    """Initialize database with proper MySQL/PostgreSQL error handling"""
    try:
        # Check if DATABASE_URL is set
        database_url = os.getenv('DATABASE_URL')
        
        if not database_url:
            print("⚠️ DATABASE_URL not found - using SQLite for now")
            print("💡 Make sure to add MySQL database in Render dashboard")
            print("🔄 Switching to SQLite fallback...")
            
            # Fallback to SQLite
            app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pluginforge.db'
            db.init_app(app)
            
            with app.app_context():
                db.create_all()
                print("✅ SQLite database created successfully!")
                create_admin_user()
            return
        
        # Support both PostgreSQL and MySQL formats
        valid_prefixes = ('postgresql://', 'postgres://', 'mysql://', 'mysql+pymysql://')
        if not any(database_url.startswith(prefix) for prefix in valid_prefixes):
            print(f"⚠️ Invalid DATABASE_URL format: {database_url}")
            print("💡 DATABASE_URL should start with 'postgresql://' or 'mysql://'")
            print("🔄 Falling back to SQLite...")
            
            # Fallback to SQLite
            app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pluginforge.db'
            db.init_app(app)
            
            with app.app_context():
                db.create_all()
                print("✅ SQLite fallback database created!")
                create_admin_user()
            return
        
        # Convert MySQL URL format for SQLAlchemy
        if database_url.startswith('mysql://'):
            database_url = database_url.replace('mysql://', 'mysql+pymysql://', 1)
            print(f"🔌 MySQL database detected - converted to SQLAlchemy format")
        elif database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
            print(f"🔌 PostgreSQL database detected - converted to SQLAlchemy format")
        elif database_url.startswith('postgresql://'):
            print(f"🔌 PostgreSQL database detected")
        elif database_url.startswith('mysql+pymysql://'):
            print(f"🔌 MySQL database detected (SQLAlchemy format)")
        
        print(f"✓ Connecting to database: {database_url[:50]}...")
        
        # Initialize with provided database URL
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
        db.init_app(app)
        
        with app.app_context():
            db.create_all()
            print("✅ Database tables created successfully!")
            create_admin_user()
            
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        print("💡 This might be expected if DATABASE_URL is not set yet")
        print("💡 The app will fall back to SQLite for now")
        
        # Fallback to SQLite
        try:
            app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pluginforge.db'
            db.init_app(app)
            
            with app.app_context():
                db.create_all()
                print("✅ SQLite fallback database created!")
                create_admin_user()
        except Exception as fallback_error:
            print(f"❌ SQLite fallback also failed: {fallback_error}")
            print("💡 Please check your DATABASE_URL configuration")

def create_admin_user():
    """Create admin user if not exists"""
    try:
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("👤 Creating admin user...")
            admin = User(
                username='admin',
                email='admin@pluginforge.com',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created successfully")
            print("📝 Login credentials: admin / admin123")
            print("⚠️  IMPORTANT: Change the admin password after first login!")
        else:
            print("ℹ️  Admin user already exists")
        
        # Verify database connection
        user_count = User.query.count()
        print(f"📊 Total users in database: {user_count}")
        
        print("✅ Database initialization completed successfully!")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")

if __name__ == "__main__":
    print("🔧 Running safe database initialization...")
    print("🚀 Production mode: Using MySQL/PostgreSQL with SQLite fallback")
    init_db_safe()
    print("✅ Database setup completed")