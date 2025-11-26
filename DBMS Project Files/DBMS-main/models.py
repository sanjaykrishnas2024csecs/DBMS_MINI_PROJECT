def init_database():
    import mysql.connector
    from config import DB_CONFIG

    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor()

    # --- Create tables safely ---
    tables = [
        """
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            phone VARCHAR(15),
            date_of_birth DATE,
            course VARCHAR(50),
            year INT,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS teachers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            teacher_id VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            phone VARCHAR(15),
            department VARCHAR(50),
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS admin_users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            email VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS parents (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            phone VARCHAR(15),
            student_id INT,
            password VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS courses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            code VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            instructor_id INT,
            credits INT,
            department VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (instructor_id) REFERENCES teachers(id)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS student_courses (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL,
            course_id INT NOT NULL,
            enrollment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
            UNIQUE KEY `enrollment_unique` (`student_id`, `course_id`)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS departments (
            id INT AUTO_INCREMENT PRIMARY KEY,
            code VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(100) NOT NULL,
            hod VARCHAR(100),
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS attendance (
            id INT AUTO_INCREMENT PRIMARY KEY,
            student_id INT NOT NULL,
            course_code VARCHAR(20) NOT NULL,
            attendance_date DATE NOT NULL,
            status VARCHAR(10) NOT NULL,
            taken_by_teacher_id INT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (taken_by_teacher_id) REFERENCES teachers(id) ON DELETE CASCADE,
            UNIQUE KEY `att_unique` (`student_id`, `course_code`, `attendance_date`)
        )
        """
    ]

    for table in tables:
        cursor.execute(table)

    # --- Safely drop 'description' column from courses if it exists ---
    cursor.execute("""
        SELECT COUNT(*) 
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_NAME='courses' AND COLUMN_NAME='description'
    """)
    if cursor.fetchone()[0]:
        cursor.execute("ALTER TABLE courses DROP COLUMN description")

    # --- Insert sample data ---

    # Sample admin user
    cursor.execute("""
        INSERT IGNORE INTO admin_users (username, password, email)
        VALUES (%s, %s, %s)
    """, ('admin', 'admin123', 'admin@rec.edu'))

    # Sample student
    cursor.execute("""
        INSERT IGNORE INTO students 
        (student_id, name, email, phone, date_of_birth, course, year, password)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, ('REC2023001', 'John Doe', 'john.doe@rec.edu', '9876543210',
          '2000-01-15', 'Computer Science', 3, 'student123'))

    # Sample teacher
    cursor.execute("""
        INSERT IGNORE INTO teachers 
        (teacher_id, name, email, phone, department, password)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, ('TREC001', 'Dr. Smith', 'smith@rec.edu', '9876543211', 'cse', 'teacher123'))

    # Sample parent (linked to John Doe)
    cursor.execute("SELECT id FROM students WHERE student_id = 'REC2023001'")
    student = cursor.fetchone()
    if student:
        cursor.execute("""
            INSERT IGNORE INTO parents 
            (name, email, phone, student_id, password)
            VALUES (%s, %s, %s, %s, %s)
        """, ('Robert Doe', 'robert.doe@email.com', '9876543212', student[0], 'parent123'))

    # Commit all changes
    conn.commit()

    # Close everything
    cursor.close()
    conn.close()

    print("Database initialized successfully!")


if __name__ == "__main__":
    init_database()
