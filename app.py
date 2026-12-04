from flask import Flask, request,redirect,render_template,url_for, session

from db_config import get_database_connection

app=Flask(__name__)

app.secret_key = 'Student_task_Manager'

#login page
@app.route('/login', methods=['GET', 'POST'])
def login():

 if request.method == 'POST':

    username = request.form['username']
    password = request.form['password']

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT * FROM user
        WHERE username = %s AND password = %s
    """

    cursor.execute(query, (username, password))

    user = cursor.fetchone()

    cursor.close()

    connection.close()

    # Check if user is authenticated
    if user:

            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            # if user present in session redirect to the dashboard
            return redirect('/')

    else:

        return render_template(
            'login.html',
            error='Invalid Username or Password'
        )

 return render_template(
    'login.html',
    error=None
)

#logout
@app.route('/logout')
def logout():

        session.clear()

        return redirect('/login')

#dashboard
@app.route('/')
def home():

    #Check if user login
    if 'user_id' not in session:

        return redirect('/login')
    
    #Create database connection
    connection=get_database_connection()

    cursor=connection.cursor()

    #-----------------------
    # total students
    #-----------------------

    cursor.execute(
        "SELECT COUNT(*) FROM students"
    )

    total_students = cursor.fetchone()[0]

    #-----------------------
    # total tasks
    #-----------------------
    
    cursor.execute(
        "SELECT COUNT(*) FROM tasks"
    )
    
    total_tasks= cursor.fetchone()[0]
    
    #-----------------------
    # total attendance
    #-----------------------

    cursor.execute(
        "SELECT COUNT(*) FROM attendance"
    )

    total_attendance = cursor.fetchone()[0]

    #-----------------------
    # total tasks
    #-----------------------
    
    cursor.execute(
         "SELECT COUNT(*) FROM student_task"
    )
    
    total_assignments= cursor.fetchone()[0]
    

    
    cursor.close()

    connection.close()

    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )
# Add Students Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():
    
    #Check if user login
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

        query = """
            INSERT INTO students (
             first_name,
             last_name,
             gender,
             mobile_number,
             email,
             course_name,
             addmission_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """
       
        cursor.execute(
            query,
            (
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

    return render_template(
        'add_student.html'
    )

#Students Page
@app.route('/students')
def students():
        
    #Check if user login
    if 'user_id' not in session:
        return redirect('/login')

    connection=get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students"

    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'students.html',
        students=student_list
    )


#Edit Student Page
@app.route('/edit_student/<int:student_id>', methods=['GET' , 'POST'])
def edit_student(student_id):
    #Check if user login
    if 'user_id' not in session:
    
         return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    #Create cursor object
    cursor = connection.cursor(dictionary=True)

    #Check from Submission
    if request.method == 'POST':
       first_name= request.form['first_name']
       last_name= request.form['last_name']
       gender= request.form['gender']
       mobile_number = request.form['mobile_number']
       email= request.form['email']
       course_name= request.form['course_name']

       #SQL update query
       query = """
            UPDATE students
            SET
                first_name =%s,
                last_name=%s,
                gender=%s,
                mobile_number=%s,
                email=%s,
                course_name=%s
            WHERE student_id= %s
        """
        #Execute query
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

        #Save changes
       connection.commit()

        #Close connection
       cursor.close()

       connection.close()

        #Redirect to students list
       return redirect('/students')

    # Fetch existing student data
    query="""
       SELECT * FROM students WHERE student_id=%s
    """

    #Execute query
    cursor.execute(query,(student_id,))

    #Fetch single student
    student= cursor.fetchone()

    #Close database connection
    cursor.close()

    connection.close()

    return render_template(
      'edit_student.html',
       student=students   
    )

# Delete student
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #MySQL delete query
    query="""
        DELETE FROM students
        WHERE student_id =%s
    """

    #execute query
    cursor.execute(query, (student_id,))

    #save changes
    connection.commit()

    #Close database connection
    cursor.close()

    connection.close()

    #Redirect to student list page
    return redirect('/students')

#Attendance Page
@app.route('/attendance', methods=['GET','POST'])
def attendance():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #Create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #Store attendance details in the table
    if request.method == 'POST':
        #Get form data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks= request.form['remarks']

        #Ssql insert query to add attendance  details

        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES
            (%s,%s,%s,%s)
        """

        #Execute query
        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
        )

        #save changes
        connection.commit()

        # redirect page
        return redirect('/attendance_report')

    # Fetch all students names in the select student
    query="""
        SELECT * FROM students
        ORDER BY first_name ASC
    """

    #Execute query
    cursor.execute(query)

    #fetch students
    student_list =cursor.fetchall()

    #close connection

    cursor.close()

    connection.close()

    # load page

    return render_template(
        'attendance.html' ,
        students=student_list
    )

#Attendance Report Page
@app.route('/attendance_report')
def attendance_report():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #create database connection
    connection=get_database_connection()

    #Create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query with inner join
    query ="""
        SELECT 

            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance

        INNER JOIN students
            ON attendance.student_id = students.student_id

        ORDER BY  attendance.attendance_id DESC
    """
    #Execute query
    cursor.execute(query)

    #fetch records
    attendance_list = cursor.fetchall()

    #close connection

    cursor.close()

    connection.close()

    #Load report page
    return render_template(
        'attendance_report.html',
        attendance_records = attendance_list
    )


#Add TASK page
@app.route('/add_task', methods=['GET','POST'])
def add_task():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #save task 
    if request.method == 'POST':
        #GET form data
        task_name =request.form['task_name']
        task_descripation = request.form['task_descripation']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']


        #create database connection
        connection = get_database_connection()

        #create cursor object
        cursor = connection.cursor(dictionary=True)

        #SQL insert query
        query = """
            INSERT INTO tasks
            (
                task_name,
                task_descripation,
                due_date,
                maximum_marks
            )
            VALUES
            (%s,%s,%s,%s)
        """

        #Execute query
        cursor.execute(
            query,
            (
                task_name,
                task_descripation,
                due_date,
                maximum_marks
            )
        )

        #Save changes
        connection.commit()

        #close connection
        cursor.close()

        connection.close()

        #redirect to the tasks list Page
        return redirect('/tasks')

    return render_template('add_task.html')


#Tasks page
@app.route('/tasks')
def tasks():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL querey to fetch all Tasks
    query = """
        SELECT * FROM tasks
        ORDER BY task_id DESC
    """

    #execute query
    cursor.execute(query)

    #Fetch tasks
    task_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    #Load  tasks list 
    return render_template(
        'tasks.html',
        tasks=task_list
    )

#Assign task to the student
@app.route('/assign_task', methods=['GET','POST'])
def assign_task():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #save assignment
    if request.method == 'POST':

        #get form data
        student_id =request.form['student_id']
        task_id =request.form['task_id']
        submission_status =request.form['submission_status']
        marks_obtained =request.form['marks_obtained']
        remarks = request.form['remarks']

        #SQL insert query
        query = """
            INSERT INTO student_task
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            VALUES
            (%s,%s,%s,%s,%s,CURDATE())
        """

        #cursor execute
        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )

        connection.commit()

        return redirect('/student_task')

    #fetch students
    cursor.execute("""
        SELECT * FROM students
        ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()

    #Fetch tasks
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_name ASC
    """)
    task_list= cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )

#student task reports
@app.route('/student_task')
def student_task():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    #SQL query with multiple joins
    query ="""
        SELECT
            student_task.student_task_id,
            student_task.submission_status,
            student_task.marks_obtained,
            student_task.submission_date,
            student_task.remarks,

            students.first_name,
            students.last_name,

            tasks.task_name,
            tasks.maximum_marks
        
            
        FROM student_task

        INNER JOIN students
          ON student_task.student_id = students.student_id

        INNER JOIN tasks
         ON student_task.task_id= tasks.task_id

        ORDER BY student_task.student_task_id DESC
    """
    cursor.execute(query)

    task_records =cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'student_task.html',
        task_records=task_records
    )

#Attendance Summary Report
@app.route('/attendance_summary')
def attendance_summary():
    #Check if user login
    if 'user_id' not in session:
        
        return redirect('/login')

    #create connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL summary query for attendance with aggregate function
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

#student performance report
@app.route('/performance_report')
def performance_report():
    #Check if user login
    if 'user_id' not in session:
            
      return redirect('/login')

    #create database connection
    connection=get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #SQL query with GROUP BY and Aggregate functions

    query="""
        SELECT

        students.student_id,
        students.first_name,
        students.last_name,
        students.course_name,

        COUNT(student_task.student_task_id) AS total_tasks,

        COALESCE(SUM(student_task.marks_obtained),0) AS total_marks,

        COALESCE(AVG(student_task.marks_obtained),0) AS average_marks,

        SUM(
            CASE
                WHEN student_task.submission_status = 'Submitted'
                THEN 1
                ELSE 0
            END
        )AS submitted_tasks

        FROM students

        LEFT JOIN student_task
            on students.student_id =student_task.student_id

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

if __name__ =='__main__':

    app.run(debug=True)