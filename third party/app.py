from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import requests

app = Flask(__name__)
DB_NAME = "notes.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
   
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quote_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT NOT NULL,
            author TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()


def fetch_and_save_quote():
    try:
       
        response = requests.get("https://openquotesapi.herokuapp.com/api/quotes/random", timeout=5)
        if response.status_code == 200:
            data = response.json()
            quote = data.get("quote", "Keep pushing forward!")
            author = data.get("author", "Unknown")
        else:
            raise Exception()
    except:
        
        quote = "The only way to do great work is to love what you do."
        author = "Steve Jobs"

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO quote_history (quote, author) VALUES (?, ?)", (quote, author))
    conn.commit()
    conn.close()
    return quote, author

@app.route('/')
def index():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT quote, author, timestamp FROM quote_history ORDER BY id DESC")
    history = cursor.fetchall()
    
    
    if not history:
        current_quote, current_author = fetch_and_save_quote()
        cursor.execute("SELECT quote, author, timestamp FROM quote_history ORDER BY id DESC")
        history = cursor.fetchall()
    else:
        current_quote, current_author = history[0][0], history[0][1]
        
    conn.close()
    return render_template('index.html', current_quote=current_quote, current_author=current_author, history=history[1:])

@app.route('/next', methods=['POST'])
def next_quote():
    fetch_and_save_quote()
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)