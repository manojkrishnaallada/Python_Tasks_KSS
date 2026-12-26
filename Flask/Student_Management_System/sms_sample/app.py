from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)
app.secret_key = 'change-this-key'  # needed to remember who is logged in

# Demo login details
USERNAME = 'admin'
PASSWORD = 'admin123'

# One page: shows the login form first, then the students
@app.route('/', methods=['GET', 'POST'])
def index():
    error = ''
    if request.method == 'POST':
        if request.form['username'].strip() == USERNAME and request.form['password'] == PASSWORD:
            session['user'] = USERNAME
            return redirect('/')
        error = 'Wrong username or password'
    return render_template('index.html', logged_in='user' in session, error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(port=5001, debug=True)
