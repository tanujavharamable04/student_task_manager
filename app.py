from flask import Flask, request, redirect, render_template, session

from db_config import get_database_connection

# Create Flask application
app = Flask(__name__)
app.secret_key = 'student_task_manager'


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT * FROM users
            WHERE username = %s AND password = %s
        """
        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        if user:
            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']
            return redirect('/')

        return render_template(
            'login.html',
            error='Invalid Username or Password'
        )

    return render_template(
        'login.html',
        error=None
    )


# Logout Route
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# Dashboard home page
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    total_assignments = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )


# Add Students Page (Sequential ID: 1, 2, 3...)
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COALESCE(MAX(student_id), 0) + 1 FROM students")
        next_student_id = cursor.fetchone()[0]

        query = """
            INSERT INTO students (
                student_id,
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, CURDATE())
        """
        cursor.execute(
            query,
            (
                next_student_id,
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/students')

    return render_template('add_student.html')


# Students Page
@app.route('/students')
def students():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students ORDER BY student_id ASC"
    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'students.html',
        students=student_list
    )


# Edit student page
@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        query = """
            UPDATE students
            SET
                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
        """
        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                student_id
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/students')

    query = "SELECT * FROM students WHERE student_id = %s"
    cursor.execute(query, (student_id,))
    student = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template(
        'edit_student.html',
        student=student
    )


# Delete student
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM attendance WHERE student_id = %s", (student_id,))
    cursor.execute("DELETE FROM student_tasks WHERE student_id = %s", (student_id,))
    cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect('/students')


# Attendance Page (Sequential attendance_id: 1, 2, 3...)
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remark = request.form.get('remark') or request.form.get('remarks') or ''

        cursor.execute("SELECT COALESCE(MAX(attendance_id), 0) + 1 AS next_id FROM attendance")
        next_attendance_id = cursor.fetchone()['next_id']

        query = """
            INSERT INTO attendance (
                attendance_id,
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(
            query,
            (
                next_attendance_id,
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/attendance_report')

    query = """
        SELECT * FROM students
        ORDER BY first_name ASC
    """
    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance.html',
        students=student_list
    )


# Attendance Report page
@app.route('/attendance_report')
def attendance_report():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark,
            students.first_name,
            students.last_name,
            students.course_name
        FROM attendance
        INNER JOIN students
            ON attendance.student_id = students.student_id
        ORDER BY attendance.attendance_id ASC
    """
    cursor.execute(query)
    attendance_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_report.html',
        attendance_record=attendance_list
    )


# Add task page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        task_name = request.form['task_name']
        task_description = request.form['task_description']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']

        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            INSERT INTO tasks (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(
            query,
            (
                task_name,
                task_description,
                due_date,
                maximum_marks
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/tasks')

    return render_template('add_task.html')


# Task page (Sequential display number: 1, 2, 3...)
@app.route('/tasks')
def tasks():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT * FROM tasks
        ORDER BY task_id ASC
    """
    cursor.execute(query)
    task_list = cursor.fetchall()

    for index, task in enumerate(task_list, start=1):
        task['sr_no'] = index

    cursor.close()
    connection.close()

    return render_template(
        'tasks.html',
        tasks=task_list
    )


# Assign Task to student
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_raw = request.form.get('marks_obtained', '').strip()
        marks_obtained = float(marks_raw) if marks_raw != '' else 0.0
        remark = request.form.get('remarks') or request.form.get('remark') or ''

        query = """
            INSERT INTO student_tasks (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remark,
                submission_date
            )
            VALUES (%s, %s, %s, %s, %s, CURDATE())
        """
        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remark
            )
        )

        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/student_tasks')

    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)
    student_list = cursor.fetchall()

    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)
    task_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )


# Student task Report
@app.route('/student_tasks')
def student_tasks():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remark,
            students.first_name,
            students.last_name,
            tasks.task_name,
            tasks.maximum_marks
        FROM student_tasks
        INNER JOIN students
            ON student_tasks.student_id = students.student_id
        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id
        ORDER BY student_tasks.student_task_id DESC
    """
    cursor.execute(query)
    task_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'student_tasks.html',
        task_records=task_records
    )


# Attendance summary report
@app.route('/attendance_summary')
def attendance_summary():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance_date,
            COUNT(attendance_id) AS total_records,
            SUM(
                CASE
                    WHEN attendance_status = 'Present'
                    THEN 1
                    ELSE 0
                END
            ) AS total_present,
            SUM(
                CASE
                    WHEN attendance_status = 'Absent'
                    THEN 1
                    ELSE 0
                END
            ) AS total_absent,
            SUM(
                CASE
                    WHEN attendance_status = 'Leave'
                    THEN 1
                    ELSE 0
                END
            ) AS total_leave
        FROM attendance
        GROUP BY attendance_date
        ORDER BY attendance_date DESC
    """
    cursor.execute(query)
    attendance_summary_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )


# Student performance report
@app.route('/performance_report')
def performance_report():
    if 'user_id' not in session:
        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name,
            COUNT(student_tasks.student_task_id) AS total_tasks,
            SUM(student_tasks.marks_obtained) AS total_marks,
            AVG(student_tasks.marks_obtained) AS average_marks,
            SUM(
                CASE
                    WHEN LOWER(TRIM(student_tasks.submission_status)) = 'submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks
        FROM students
        LEFT JOIN student_tasks
            ON students.student_id = student_tasks.student_id
        GROUP BY
            students.student_id,
            students.first_name,
            students.last_name,
            students.course_name
        ORDER BY total_marks DESC
    """
    cursor.execute(query)
    performance_records = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )


if __name__ == '__main__':
    app.run(debug=True)