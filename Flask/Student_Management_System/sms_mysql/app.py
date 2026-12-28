from flask import Flask, render_template, request, redirect, session, url_for

app = Flask(__name__)
app.secret_key = 'change-this-key'  # needed to remember who is logged in
USERNAME, PASSWORD = 'admin', 'admin123'  # demo login
API_URL = 'http://localhost:8000/students'  # address of server.py

# Makes these values available in every page
@app.context_processor
def shared():
    return {'api_url': API_URL, 'logged_in': 'user' in session}

# Landing page
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = ''
    if request.method == 'POST':
        if request.form['username'].strip() == USERNAME and request.form['password'] == PASSWORD:
            session['user'] = USERNAME
            return redirect(url_for('page', name='dashboard'))
        error = 'Wrong username or password'
    return render_template('login.html', error=error)

# Pages that need login
@app.route('/<any(dashboard, students, add, departments, attendance):name>')
def page(name):
    if 'user' not in session:
        return redirect(url_for('login'))
    return render_template(name + '.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(port=5001, debug=True)
