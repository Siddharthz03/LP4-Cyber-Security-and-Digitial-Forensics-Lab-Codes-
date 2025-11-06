from flask import Flask, request

app = Flask(__name__)
app.config['DEBUG'] = True   # dangerous in production

# hardcoded credentials (insecure)
USERNAME = "alice"
PASSWORD = "pass123"

@app.route('/')
def index():
    return "Vulnerable Flask (HTTP) on port 5000"

# insecure login: sends/receives plaintext, compares naive strings
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username','')
        p = request.form.get('password','')
        if u == USERNAME and p == PASSWORD:
            return f"Welcome {u}"
        else:
            return "Login failed", 401
    return '''
    <form method="post">
      <input name="username">
      <input name="password" type="password">
      <input type="submit" value="Login">
    </form>
    '''

# intentionally leaks a secret (for demo)
@app.route('/leak')
def leak():
    return "API_SECRET=SECRET_ABC_123 hii how are you"

# simple endpoint to trigger an error (shows debug stacktrace)
@app.route('/boom')
def boom():
    raise RuntimeError("Deliberate error for demo")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
