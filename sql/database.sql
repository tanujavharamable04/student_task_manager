USE student_task_manager;

CREATE TABLE students
(
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    gender VARCHAR(20),
    mobile_number VARCHAR(15),
    email VARCHAR(150),
    course_name VARCHAR(150),
    admission_date DATE
);

CREATE TABLE tasks
(
    task_id INT PRIMARY KEY AUTO_INCREMENT,
    task_name VARCHAR(150),
    task_description TEXT,
    due_date DATE,
    maximum_marks DECIMAL(8,2)
);

CREATE TABLE attendance
(
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    attendance_date DATE,
    attendance_status VARCHAR(20),
    remark TEXT,

    FOREIGN KEY (student_id)
    REFERENCES students(student_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE
);

CREATE TABLE student_tasks
(
    student_task_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    task_id INT,
    submission_status VARCHAR(30),
    marks_obtained DECIMAL(8,2),
    remark TEXT,
    submission_date DATE,

    FOREIGN KEY (student_id)
    REFERENCES students(student_id)
    ON DELETE CASCADE
    ON UPDATE CASCADE
);

create table users
(
   user_id int primary key AUTO_INCREMENT,
   username VARCHAR(100),
   password VARCHAR(100),
   full_name VARCHAR(200)
);

INSERT INTO users
(
   username,
   password,
   full_name
 )
VALUES
(
    'admin',
    'admin123',
    'System Administrator'
);

SHOW TABLES;
SELECT * FROM users;
