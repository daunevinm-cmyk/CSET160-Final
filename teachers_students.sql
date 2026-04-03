-- CREATE DATABASE teachers_students;

use teachers_students;

CREATE TABLE students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    email VARCHAR(100),
    password_hash TEXT
);

CREATE TABLE teachers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    email VARCHAR(100),
    password_hash TEXT
);

SELECT * FROM students;
SELECT * FROM teachers;

INSERT INTO students (username, email, password_hash)
VALUES ('john_doe', 'john@email.com', 'hashed_password_here');

