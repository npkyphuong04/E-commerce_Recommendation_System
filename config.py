"""
Configuration file for MySQL database connection
Update these settings according to your MySQL setup
"""

# MySQL Database Configuration
MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # Empty password (default for XAMPP/WAMP)
    'database': 'ecom',
    'charset': 'utf8mb4'
}

# SQLAlchemy Database URI
def get_database_uri():
    """Generate SQLAlchemy database URI from config"""
    return f"mysql+pymysql://{MYSQL_CONFIG['user']}:{MYSQL_CONFIG['password']}@{MYSQL_CONFIG['host']}/{MYSQL_CONFIG['database']}?charset={MYSQL_CONFIG['charset']}"

