from flask import Flask, jsonify, request
import os
from flask_cors import CORS
import mysql.connector as sql
from dotenv import load_dotenv



# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
CORS(app, supports_credentials=True, methods=["GET", "POST"], allow_headers=["Content-Type"])

# Connect to MySQL database with error handling
try:
    db = sql.connect(
        host=os.getenv("HOST"),
        user=os.getenv("USERNAME"),
        password=os.getenv("PASSWORD"),
        database=os.getenv("DATABASE"),

    )
    cursor = db.cursor(dictionary=True)
except Exception as e:
    db = None
    cursor = None
    print(f"Database connection failed: {e}")


@app.route('/api/song') 
def home():
    return jsonify({"message": "Welcome to Songs API"})



@app.route('/api/songs', methods=['GET'])  # for fetching all songs
def fetch_all_data():
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    try:
        cursor.execute('select * from songs')
        res = cursor.fetchall()
        return jsonify(res), 200 
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/artists', methods=['GET'])  # for fetching all artists
def get_artists(): 
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    try:
        cursor.execute('select * from Artists')
        res = cursor.fetchall()
        return jsonify(res), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/artists', methods=['POST'])  # for adding new artists
def add_artist():
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    try:
        data = request.get_json()
        Artist_name = data.get('Artist_name')
        if not Artist_name:
            return jsonify({'error': 'Missing data'}), 400
        q = "INSERT INTO Artists (Artist_name) VALUES (%s)"
        values = (Artist_name,)
        cursor.execute(q, values)
        db.commit()
        return jsonify({'message': 'Artist added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
 
@app.route('/api/artists/<int:id>', methods=['PUT'])  # for updating artist details
def update_artist(id):
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    data = request.get_json()
    Artist_name = data.get('Artist_name')
    if not Artist_name:
        return jsonify({'error': 'Missing data'}), 400
    try:
        cursor.execute('update Artists set Artist_name=%s where id=%s', (Artist_name, id,))
        db.commit()
        return jsonify({'message': 'Artist updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
@app.route('/api/songs', methods=['POST'])  # for adding new songs
def post_data():
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    try:
        data = request.get_json()
        filename = data.get('filename')
        url = data.get('url')
        type_ = data.get('type')
        Artist_id = data.get('Artist_id')
        if not all([filename, url, type_, Artist_id]):
            return jsonify({'error': 'Missing data'}), 400

        # Check if Artist_id exists in Artists table
        cursor.execute('SELECT 1 FROM Artists WHERE id = %s', (Artist_id,))
        artist_exists = cursor.fetchone()
        if not artist_exists:
            return jsonify({'error': 'Artist_id does not exist in Artists table'}), 400

        q = "INSERT INTO songs (filename, url, type, Artist_id) VALUES (%s, %s, %s, %s)"
        values = (filename, url, type_, Artist_id)
        cursor.execute(q, values)
        db.commit()
        return jsonify({'message': 'Song added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/songs/<int:id>', methods=['PUT'])  # for updating song details
def update(id):
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    data = request.get_json()
    filename = data.get('filename')
    if not filename:
        return jsonify({'error': 'Missing data'}), 400
    try:
        cursor.execute('update songs set filename=%s where id=%s', (filename, id,))
        db.commit()
        return jsonify({'message': 'Song updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/songs/<int:id>', methods=['GET'])  # for fetching song by id
def fetch_id(id):
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    try:
        cursor.execute('select * from songs where id=%s', (id,))
        res = cursor.fetchall()
        return jsonify(res), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500 
    
@app.route('/api/Artists/<int:id>', methods=['GET'])  # for fetching artist by id
def fetch_artist_id(id):
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    try:
        cursor.execute('select * from Artists where id=%s', (id,))
        res = cursor.fetchall()
        return jsonify(res), 200 
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/songs/search', methods=["GET"])  # fetching songs by partial artist name
def fetch_by_artistname():
    if not cursor:
        return jsonify({'error': 'Database connection not available'}), 500
    name_query = request.args.get('q', '')
    try: 
        cursor.execute('''
            SELECT s.*
            FROM songs AS s
            JOIN Artists AS a ON s.Artist_id = a.id
            WHERE a.Artist_name LIKE %s
        ''', (f"%{name_query}%",))
        res = cursor.fetchall()
        return jsonify(res), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500



if __name__ == '__main__':
    app.run(debug=True)