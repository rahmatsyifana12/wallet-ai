import sqlite3
import bcrypt
from datetime import datetime
from typing import Optional, List, Dict, Any
import json

class Database:
    def __init__(self, db_path: str = "wallet.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Expenses table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                category TEXT,
                payment_method TEXT,
                date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Income table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS income (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                source TEXT,
                date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def register_user(self, username: str, email: str, password: str) -> bool:
        """Register a new user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Hash password
            password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            
            cursor.execute('''
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            ''', (username, email, password_hash))
            
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate user and return user data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, password_hash
            FROM users WHERE username = ?
        ''', (username,))
        
        user = cursor.fetchone()
        conn.close()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user[3]):
            return {
                'id': user[0],
                'username': user[1],
                'email': user[2]
            }
        return None
    
    def add_expense(self, user_id: int, amount: float, description: str, 
                   category: str = None, payment_method: str = None, 
                   date: str = None) -> bool:
        """Add a new expense"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO expenses (user_id, amount, description, category, payment_method, date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, amount, description, category, payment_method, date))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def add_income(self, user_id: int, amount: float, description: str,
                  source: str = None, date: str = None) -> bool:
        """Add a new income"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
            
            cursor.execute('''
                INSERT INTO income (user_id, amount, description, source, date)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, amount, description, source, date))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_expenses(self, user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get user expenses"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, amount, description, category, payment_method, date, created_at
            FROM expenses WHERE user_id = ?
            ORDER BY date DESC, created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        
        expenses = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': exp[0],
                'amount': exp[1],
                'description': exp[2],
                'category': exp[3],
                'payment_method': exp[4],
                'date': exp[5],
                'created_at': exp[6]
            }
            for exp in expenses
        ]
    
    def get_income(self, user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get user income"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, amount, description, source, date, created_at
            FROM income WHERE user_id = ?
            ORDER BY date DESC, created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        
        income = cursor.fetchall()
        conn.close()
        
        return [
            {
                'id': inc[0],
                'amount': inc[1],
                'description': inc[2],
                'source': inc[3],
                'date': inc[4],
                'created_at': inc[5]
            }
            for inc in income
        ]
    
    def update_expense(self, expense_id: int, user_id: int, **kwargs) -> bool:
        """Update an expense"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build dynamic update query
            set_clauses = []
            values = []
            
            for key, value in kwargs.items():
                if key in ['amount', 'description', 'category', 'payment_method', 'date']:
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
            
            if not set_clauses:
                return False
            
            values.extend([expense_id, user_id])
            
            query = f'''
                UPDATE expenses 
                SET {', '.join(set_clauses)}
                WHERE id = ? AND user_id = ?
            '''
            
            cursor.execute(query, values)
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception:
            return False
    
    def update_income(self, income_id: int, user_id: int, **kwargs) -> bool:
        """Update an income"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Build dynamic update query
            set_clauses = []
            values = []
            
            for key, value in kwargs.items():
                if key in ['amount', 'description', 'source', 'date']:
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
            
            if not set_clauses:
                return False
            
            values.extend([income_id, user_id])
            
            query = f'''
                UPDATE income 
                SET {', '.join(set_clauses)}
                WHERE id = ? AND user_id = ?
            '''
            
            cursor.execute(query, values)
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception:
            return False
    
    def delete_expense(self, expense_id: int, user_id: int) -> bool:
        """Delete an expense"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM expenses WHERE id = ? AND user_id = ?
            ''', (expense_id, user_id))
            
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception:
            return False
    
    def delete_income(self, income_id: int, user_id: int) -> bool:
        """Delete an income"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM income WHERE id = ? AND user_id = ?
            ''', (income_id, user_id))
            
            conn.commit()
            conn.close()
            return cursor.rowcount > 0
        except Exception:
            return False
    
    def get_balance(self, user_id: int) -> Dict[str, float]:
        """Get user's balance summary"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get total income
        cursor.execute('SELECT SUM(amount) FROM income WHERE user_id = ?', (user_id,))
        total_income = cursor.fetchone()[0] or 0.0
        
        # Get total expenses
        cursor.execute('SELECT SUM(amount) FROM expenses WHERE user_id = ?', (user_id,))
        total_expenses = cursor.fetchone()[0] or 0.0
        
        conn.close()
        
        return {
            'total_income': total_income,
            'total_expenses': total_expenses,
            'balance': total_income - total_expenses
        }
