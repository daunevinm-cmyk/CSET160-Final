from flask import Flask, render_template, request, redirect, session
from sqlalchemy import create_engine, text

app = Flask(__name__)
app.secret_key = "secret123"

conn_str = "mysql://root:cset155@localhost/teachers_students"
engine = create_engine(conn_str, echo=True)

@app.route('/')
def index():
    return render_template('base.html')

@app.route('/sr')
def sr():
    return render_template('student_register.html')

@app.route("/add_student", methods=["POST"])
def add_student():
    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]
    
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO students (username, email, password_hash) VALUES (:username, :email, :password)"),
            {"username": username, "email": email, "password": password}
        )

    return redirect("/account")

@app.route('/tr')
def tr():
    return render_template('teacher_register.html')
  
@app.route("/add_teacher", methods=["POST"])
def add_teacher():
    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")

    if not username or not email or not password:
        return "Missing form data", 400

    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO teachers (username, email, password_hash) VALUES (:username, :email, :password)"),
            {"username": username, "email": email, "password": password}
        )

    return redirect("/account")

@app.route('/account')
def account():
    with engine.connect() as conn:
        students = conn.execute(text("SELECT * FROM students")).mappings().all()
        teachers = conn.execute(text("SELECT * FROM teachers")).mappings().all()

    return render_template("accounts.html", students=students, teachers=teachers)

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/login_user', methods=["POST"])
def login_user():
    email = request.form.get("email")
    password = request.form.get("password")

    with engine.connect() as conn:
        student = conn.execute(
            text("SELECT * FROM students WHERE email = :email AND password_hash = :password"),
            {"email": email, "password": password}
        ).mappings().first()

        teacher = conn.execute(
            text("SELECT * FROM teachers WHERE email = :email AND password_hash = :password"),
            {"email": email, "password": password}
        ).mappings().first()

    if student:
        session["user_type"] = "student"
        session["username"] = student["username"]
        return redirect("/student_tests")

    if teacher:
        session["user_type"] = "teacher"
        session["username"] = teacher["username"]
        return redirect("/Teacher_login")

    return "Invalid login"

@app.route('/Teacher_login')
def Tlogin():
    if session.get("user_type") != "teacher":
        return "Access denied", 403

    return render_template('teacher_logged_in.html', username=session.get("username"))

@app.route('/create_test')
def create_test():
    if session.get("user_type") != "teacher":
        return "Access denied", 403

    return render_template('create_test.html')

@app.route('/add_test', methods=['POST'])
def add_test():
    if session.get("user_type") != "teacher":
        return "Access denied", 403

    tname = request.form.get("tname")

    q1 = request.form.get("q1")
    q2 = request.form.get("q2")
    q3 = request.form.get("q3")
    q4 = request.form.get("q4")
    q5 = request.form.get("q5")

    a1 = request.form.get("a1")
    a2 = request.form.get("a2")
    a3 = request.form.get("a3")
    a4 = request.form.get("a4")
    a5 = request.form.get("a5")

    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO tests 
                (tname, question1, question2, question3, question4, question5,
                 answer1, answer2, answer3, answer4, answer5)
                VALUES 
                (:tname, :q1, :q2, :q3, :q4, :q5,
                 :a1, :a2, :a3, :a4, :a5)
            """),
            {
                "tname": tname,
                "q1": q1,
                "q2": q2,
                "q3": q3,
                "q4": q4,
                "q5": q5,
                "a1": a1,
                "a2": a2,
                "a3": a3,
                "a4": a4,
                "a5": a5
            }
        )

    return redirect('/Teacher_login')

@app.route('/view_tests')
def view_tests():
    with engine.connect() as conn:
        tests = conn.execute(text("SELECT * FROM tests")).mappings().all()

    return render_template("view_tests.html", tests=tests)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/student_tests')
def student_tests():
    if session.get("user_type") != "student":
        return "Access denied", 403

    with engine.connect() as conn:
        tests = conn.execute(text("SELECT * FROM tests")).mappings().all()

    return render_template("student_tests.html", tests=tests)

@app.route('/take_test/<int:test_id>')
def take_test(test_id):
    if session.get("user_type") != "student":
        return "Access denied", 403

    with engine.connect() as conn:
        test = conn.execute(
            text("SELECT * FROM tests WHERE id = :id"),
            {"id": test_id}
        ).mappings().first()

    return render_template("take_test.html", test=test)

@app.route('/submit_test/<int:test_id>', methods=['POST'])
def submit_test(test_id):
    if session.get("user_type") != "student":
        return "Access denied", 403

    student_name = session.get("username")

    # student answers
    a1 = request.form.get("a1")
    a2 = request.form.get("a2")
    a3 = request.form.get("a3")
    a4 = request.form.get("a4")
    a5 = request.form.get("a5")

    with engine.connect() as conn:
        test = conn.execute(
            text("SELECT * FROM tests WHERE id = :id"),
            {"id": test_id}
        ).mappings().first()

    score = 0

    if a1 == test["answer1"]:
        score += 1
    if a2 == test["answer2"]:
        score += 1
    if a3 == test["answer3"]:
        score += 1
    if a4 == test["answer4"]:
        score += 1
    if a5 == test["answer5"]:
        score += 1

    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO test_results (student_name, test_id, score)
                VALUES (:student_name, :test_id, :score)
            """),
            {
                "student_name": student_name,
                "test_id": test_id,
                "score": score
            }
        )

    return f"You scored {score}/5"

@app.route('/view_results')
def view_results():
    if session.get("user_type") != "teacher":
        return "Access denied", 403

    with engine.connect() as conn:
        results = conn.execute(text("""
            SELECT tr.id, tr.student_name, tr.test_id, tr.score, t.tname
            FROM test_results tr
            JOIN tests t ON tr.test_id = t.id
        """)).mappings().all()

    return render_template("view_results.html", results=results)


if __name__ == '__main__':
    app.run(debug=True)