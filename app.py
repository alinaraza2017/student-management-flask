import os
import mysql.connector
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

PAGE = '''<h1>Student Management</h1>
<form method="post"><input id="name" name="name" required maxlength="100">
<button id="add">Add student</button></form>
<ul id="records">{% for row in rows %}<li>{{ row[0] }}</li>
{% endfor %}</ul>'''


def db():
    return mysql.connector.connect(host=os.environ.get('DB_HOST', 'db'),
                                   user='student',
                                   password=os.environ['DB_PASSWORD'],
                                   database='school')


@app.route('/', methods=['GET', 'POST'])
def index():
    conn = db()
    cur = conn.cursor()
    cur.execute('CREATE TABLE IF NOT EXISTS students '
                '(id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100))')
    if request.method == 'POST':
        cur.execute('INSERT INTO students(name) VALUES (%s)',
                    (request.form['name'],))
        conn.commit()
        cur.close()
        conn.close()
        return redirect('/')
    cur.execute('SELECT name FROM students ORDER BY id DESC')
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(PAGE, rows=rows)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
