#!/usr/bin/env python3
"""
Sample external code with various code smells for testing
"""

class DatabaseManager:
    """A class that does too many things - God Class smell"""
    
    def __init__(self):
        self.connection = None
        self.users = {}
        self.products = {}
        self.orders = {}
        self.logs = []
        self.cache = {}
        self.config = {}
        self.stats = {}
        self.temp_data = {}
    
    def connect_to_database(self, host, port, username, password, database, ssl_mode, timeout, retries, pool_size, max_connections):
        # Large Parameter List smell
        self.connection = f"Connected to {host}:{port}"
        return True
    
    def process_user_data(self, user_id, user_name, user_email, user_phone, user_address, user_city, user_country, user_postal, user_dob, user_gender, user_preferences, user_settings, user_permissions, user_roles, user_groups, user_tags, user_notes, user_metadata, user_flags, user_status):
        # Another Large Parameter List smell
        if user_id in self.users:
            return False
        
        # Magic Numbers smell
        if len(user_name) > 50:
            return False
        if len(user_email) > 100:
            return False
        if user_id < 1000:
            return False
        
        # Long Method smell - too many responsibilities
        self.users[user_id] = {
            'name': user_name,
            'email': user_email,
            'phone': user_phone,
            'address': user_address,
            'city': user_city,
            'country': user_country,
            'postal': user_postal,
            'dob': user_dob,
            'gender': user_gender,
            'preferences': user_preferences,
            'settings': user_settings,
            'permissions': user_permissions,
            'roles': user_roles,
            'groups': user_groups,
            'tags': user_tags,
            'notes': user_notes,
            'metadata': user_metadata,
            'flags': user_flags,
            'status': user_status
        }
        
        # More magic numbers
        if len(self.users) > 10000:
            self.cleanup_old_users()
        
        # Logging
        self.logs.append(f"User {user_id} created")
        
        # Update statistics
        self.stats['total_users'] = len(self.users)
        self.stats['active_users'] = len([u for u in self.users.values() if u['status'] == 'active'])
        
        # Cache management
        self.cache[f"user_{user_id}"] = self.users[user_id]
        
        # Email notification
        self.send_notification(user_email, "Welcome!")
        
        # Database backup
        self.backup_user_data(user_id)
        
        return True
    
    def calculate_discount_v1(self, order_total, user_loyalty, user_age, user_region):
        # Duplicated Code smell - similar to calculate_discount_v2
        discount = 0.0
        if order_total > 100:
            discount += order_total * 0.05
        if order_total > 500:
            discount += order_total * 0.10
        if user_loyalty > 3:
            discount += order_total * 0.02
        if user_age > 65:
            discount += order_total * 0.03
        return discount
    
    def calculate_discount_v2(self, order_total, user_loyalty, user_age, user_region):
        # Duplicated Code smell - similar to calculate_discount_v1
        discount = 0.0
        if order_total > 100:
            discount += order_total * 0.05
        if order_total > 500:
            discount += order_total * 0.10
        if user_loyalty >= 4:  # Slight variation
            discount += order_total * 0.02
        if user_age >= 65:  # Slight variation
            discount += order_total * 0.03
        return discount
    
    def cleanup_old_users(self):
        # Magic numbers
        cutoff_date = 2020
        users_to_remove = []
        for user_id, user_data in self.users.items():
            if user_data.get('created_year', 2023) < cutoff_date:
                users_to_remove.append(user_id)
        
        for user_id in users_to_remove:
            del self.users[user_id]
    
    def send_notification(self, email, message):
        # Magic numbers
        if len(message) > 200:
            message = message[:200]
        print(f"Email to {email}: {message}")
    
    def backup_user_data(self, user_id):
        # Magic numbers
        if user_id % 100 == 0:  # Backup every 100th user
            print(f"Backing up user {user_id}")


class ReportGenerator:
    def generate_user_report(self, db_manager, user_id):
        # Feature Envy smell - uses db_manager's data more than its own
        user_data = db_manager.users.get(user_id)
        total_users = len(db_manager.users)
        active_users = len([u for u in db_manager.users.values() if u['status'] == 'active'])
        recent_logs = [log for log in db_manager.logs if 'created' in log]
        
        return {
            'user': user_data,
            'total_users': total_users,
            'active_users': active_users,
            'recent_activity': len(recent_logs)
        }


if __name__ == "__main__":
    db = DatabaseManager()
    db.connect_to_database("localhost", 5432, "user", "pass", "mydb", "require", 30, 3, 10, 100)
    db.process_user_data(1, "John", "john@example.com", "123-456-7890", "123 Main St", "City", "Country", "12345", "1990-01-01", "M", {}, {}, [], [], [], [], "", {}, [], "active")
    print("Sample external code executed successfully")
