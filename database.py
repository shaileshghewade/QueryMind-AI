import sqlite3

DB_NAME = "company.db"


def get_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    connection = get_connection()
    cursor = connection.cursor()

    # Departments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            department_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            location TEXT NOT NULL
        )
    """)

    # Employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            salary REAL NOT NULL,
            job_role TEXT NOT NULL,
            hire_date TEXT NOT NULL,
            department_id INTEGER NOT NULL,
            FOREIGN KEY (department_id)
                REFERENCES departments(department_id)
        )
    """)

    # Projects table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            project_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            budget REAL NOT NULL,
            department_id INTEGER NOT NULL,
            FOREIGN KEY (department_id)
                REFERENCES departments(department_id)
        )
    """)

    connection.commit()
    connection.close()

def insert_sample_data():
    connection = get_connection()
    cursor = connection.cursor()

    departments = [
        (1, "IT", "Mumbai"),
        (2, "HR", "Thane"),
        (3, "Finance", "Pune"),
        (4, "Marketing", "Mumbai"),
        (5, "Operations", "Navi Mumbai")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO departments
        (department_id, name, location)
        VALUES (?, ?, ?)
    """, departments)

    employees = [
        (101, "Rahul Sharma", 65000, "Software Developer", "2023-01-15", 1),
        (102, "Priya Patil", 75000, "AI Engineer", "2022-06-10", 1),
        (103, "Amit Deshmukh", 55000, "Python Developer", "2024-02-20", 1),
        (104, "Sneha Joshi", 85000, "Data Scientist", "2022-08-12", 1),
        (105, "Rohan Gupta", 48000, "Data Analyst", "2025-03-01", 1),
        (106, "Neha Singh", 95000, "IT Manager", "2020-05-18", 1),

        (107, "Anjali More", 45000, "HR Executive", "2023-04-10", 2),
        (108, "Vikram Shah", 70000, "HR Manager", "2021-09-15", 2),
        (109, "Pooja Jadhav", 35000, "Recruiter", "2025-01-20", 2),
        (110, "Karan Mehta", 42000, "HR Analyst", "2024-06-25", 2),
        (111, "Riya Kulkarni", 38000, "HR Associate", "2025-07-10", 2),
        (112, "Aditya Rao", 52000, "Talent Acquisition Specialist", "2023-11-05", 2),

        (113, "Sameer Khan", 60000, "Financial Analyst", "2022-03-18", 3),
        (114, "Kavita Nair", 90000, "Finance Manager", "2020-07-12", 3),
        (115, "Akash Verma", 40000, "Accountant", "2024-08-21", 3),
        (116, "Meera Pawar", 58000, "Auditor", "2023-05-11", 3),
        (117, "Siddharth Jain", 46000, "Finance Executive", "2024-10-01", 3),
        (118, "Isha Kapoor", 32000, "Accounts Assistant", "2025-09-15", 3),

        (119, "Arjun Malhotra", 72000, "Marketing Manager", "2021-04-15", 4),
        (120, "Simran Kaur", 47000, "Digital Marketer", "2023-07-20", 4),
        (121, "Nikhil Shinde", 36000, "Content Writer", "2025-02-12", 4),
        (122, "Tanvi Sawant", 42000, "SEO Specialist", "2024-03-25", 4),
        (123, "Yash Chavan", 50000, "Marketing Analyst", "2023-12-01", 4),
        (124, "Divya Mishra", 34000, "Social Media Executive", "2025-06-17", 4),

        (125, "Sagar Naik", 78000, "Operations Manager", "2021-02-10", 5),
        (126, "Komal Yadav", 45000, "Operations Analyst", "2023-08-14", 5),
        (127, "Manish Thakur", 39000, "Logistics Executive", "2024-11-05", 5),
        (128, "Aditi Bhosale", 51000, "Business Analyst", "2023-01-09", 5),
        (129, "Pranav Joshi", 33000, "Operations Associate", "2025-04-18", 5),
        (130, "Shreya Desai", 56000, "Supply Chain Analyst", "2022-10-22", 5)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO employees
        (employee_id, name, salary, job_role, hire_date, department_id)
        VALUES (?, ?, ?, ?, ?, ?)
    """, employees)

    projects = [
        (201, "AI Chatbot Development", 500000, 1),
        (202, "Cloud Migration", 750000, 1),

        (203, "Employee Training Program", 150000, 2),
        (204, "Recruitment Automation", 250000, 2),

        (205, "Financial Forecasting", 400000, 3),
        (206, "Automated Expense Management", 300000, 3),

        (207, "Digital Marketing Campaign", 350000, 4),
        (208, "Customer Analytics", 450000, 4),

        (209, "Supply Chain Optimization", 600000, 5),
        (210, "Inventory Management System", 550000, 5)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO projects
        (project_id, name, budget, department_id)
        VALUES (?, ?, ?, ?)
    """, projects)

    connection.commit()
    connection.close()

def verify_database():
    connection = get_connection()
    cursor = connection.cursor()

    tables = ["departments", "employees", "projects"]

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]

        print(f"{table}: {count} records")

    connection.close()



if __name__ == "__main__":
    create_tables()
    insert_sample_data()
    verify_database()
    print("Database initialized successfully!")