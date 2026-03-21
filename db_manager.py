import sqlite3
import json
from datetime import datetime


DB_NAME = 'olx_listings.db'


def init_db():
    """Initialize the database schema."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            search_term TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS listings (
            id TEXT PRIMARY KEY,
            search_id INTEGER NOT NULL,
            title TEXT,
            user_name TEXT,
            description TEXT,
            created_at TEXT,
            car_body_type TEXT,
            ad_id TEXT,
            is_business INTEGER,
            price_display TEXT,
            price_value REAL,
            location TEXT,
            raw_data TEXT,
            FOREIGN KEY (search_id) REFERENCES searches(id)
        )
    ''')
    
    conn.commit()
    conn.close()


def save_listings(search_term, listings):
    """Save listings to database and return search_id."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Insert search record
    cursor.execute('INSERT INTO searches (search_term) VALUES (?)', (search_term,))
    search_id = cursor.lastrowid
    
    # Insert listings
    for item in listings:
        listing_id = item.get('id', '')
        if not listing_id:
            continue
            
        title = item.get('title', '')
        user_name = item.get('user_name', '')
        description = item.get('description', '')
        created_at = item.get('created_at', '')
        car_body_type = item.get('car_body_type', '')
        ad_id = item.get('ad_id', '')
        is_business = 1 if item.get('is_business') else 0
        
        price = item.get('price', {}).get('value', {})
        price_display = price.get('display', '') if isinstance(price, dict) else ''
        price_value_data = price.get('raw', {}) if isinstance(price, dict) else {}
        price_value = price_value_data if isinstance(price_value_data, (int, float)) else None
        
        location = item.get('locations_resolved', {}).get('SUBLOCALITY_LEVEL_1_name', '')
        raw_data = json.dumps(item, ensure_ascii=False)
        
        cursor.execute('''
            INSERT OR REPLACE INTO listings 
            (id, search_id, title, user_name, description, created_at, car_body_type, ad_id, is_business, price_display, price_value, location, raw_data)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (listing_id, search_id, title, user_name, description, created_at, car_body_type, ad_id, is_business, price_display, price_value, location, raw_data))
    
    conn.commit()
    conn.close()
    
    return search_id


def get_all_searches():
    """Get all search records."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, search_term, created_at FROM searches ORDER BY created_at DESC')
    results = cursor.fetchall()
    conn.close()
    
    return results


def get_listings_by_search(search_id):
    """Get all listings for a specific search."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, title, user_name, description, created_at, car_body_type, ad_id, is_business, price_display
        FROM listings
        WHERE search_id = ?
        ORDER BY created_at DESC
    ''', (search_id,))
    
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return results


def get_search_by_term(search_term):
    """Get the most recent search for a given term."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, search_term, created_at FROM searches 
        WHERE search_term = ? 
        ORDER BY created_at DESC 
        LIMIT 1
    ''', (search_term,))
    
    result = cursor.fetchone()
    conn.close()
    
    return result


def filter_listings(search_id, filters=None, sort_by=None, sort_order='ASC'):
    """
    Get listings with optional filtering and sorting.
    
    Args:
        search_id: The search ID
        filters: Dict with optional keys: 'title', 'min_price', 'max_price', 'location', 'car_body_type', 'is_business'
        sort_by: Column to sort by ('id', 'title', 'price_value', 'created_at', etc.)
        sort_order: 'ASC' or 'DESC'
    
    Returns:
        List of filtered and sorted listings
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = '''
        SELECT id, title, user_name, description, created_at, car_body_type, ad_id, is_business, price_display, price_value, location
        FROM listings
        WHERE search_id = ?
    '''
    params = [search_id]
    
    # Apply filters
    if filters:
        if filters.get('title'):
            query += ' AND title LIKE ?'
            params.append(f"%{filters['title']}%")
        
        if filters.get('min_price'):
            try:
                min_p = float(filters['min_price'])
                query += ' AND price_value >= ?'
                params.append(min_p)
            except (ValueError, TypeError):
                pass
        
        if filters.get('max_price'):
            try:
                max_p = float(filters['max_price'])
                query += ' AND price_value <= ?'
                params.append(max_p)
            except (ValueError, TypeError):
                pass
        
        if filters.get('location'):
            query += ' AND location LIKE ?'
            params.append(f"%{filters['location']}%")
        
        if filters.get('car_body_type'):
            query += ' AND car_body_type = ?'
            params.append(filters['car_body_type'])
        
        if filters.get('is_business') is not None:
            query += ' AND is_business = ?'
            params.append(1 if filters['is_business'] else 0)
    
    # Apply sorting
    if sort_by and sort_by in ['id', 'title', 'price_value', 'created_at', 'location', 'car_body_type']:
        sort_order = 'DESC' if sort_order.upper() == 'DESC' else 'ASC'
        query += f' ORDER BY {sort_by} {sort_order}'
    else:
        query += ' ORDER BY created_at DESC'
    
    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return results


def get_raw_data_by_search(search_id):
    """Get the raw JSON data for all listings in a search."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT raw_data FROM listings WHERE search_id = ?', (search_id,))
    rows = cursor.fetchall()
    conn.close()
    return [json.loads(row[0]) for row in rows if row[0]]


def get_listing_by_id(listing_id):
    """Get full listing details by ID."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM listings WHERE id = ?
    ''', (listing_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    return dict(result) if result else None
