-- schema.sql
-- AI Academic Advising Assistant
-- Author: Yusra Batool

-- Student academic records
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    major TEXT NOT NULL,
    gpa REAL NOT NULL,
    credits_completed INTEGER NOT NULL,
    credits_required INTEGER NOT NULL,
    remaining_courses TEXT NOT NULL,
    planned_courses TEXT NOT NULL DEFAULT ''
);

-- Course catalog
CREATE TABLE IF NOT EXISTS courses (
    course_id TEXT PRIMARY KEY,
    course_name TEXT NOT NULL,
    credits INTEGER NOT NULL,
    prerequisite TEXT NOT NULL,
    schedule TEXT NOT NULL,
    available_seats INTEGER NOT NULL
);

-- Registration requests awaiting advisor approval
CREATE TABLE IF NOT EXISTS change_requests (
    number INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    course_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

-- Populate student records
INSERT OR IGNORE INTO students
(student_id, name, major, gpa, credits_completed,
 credits_required, remaining_courses, planned_courses)
VALUES
('S101', 'Trevor Leo', 'Business Analytics', 3.50,
 90, 120, 'ISM3232, ISM4212, ISM4402', ''),

('S102', 'Mohammad Abdul', 'Business Analytics', 3.72,
 105, 120, 'ISM4402, ISM4212', ''),

('S103', 'Taylor Brooks', 'Finance', 3.21,
 60, 120, 'FIN3403, QMB3200', ''),

('S104', 'Amy Tran', 'Marketing', 3.85,
 108, 120, 'MAR3023, QMB3200', ''),

('S105', 'Jamie Wilson', 'Business Analytics', 2.95,
 75, 120, 'ISM3232, ISM4212, QMB3200', ''),

('S106', 'Morgan Willow', 'Finance', 3.40,
 96, 120, 'FIN3403, QMB3200', ''),

('S107', 'Yusra Batool', 'Business Analytics', 4.00,
 108, 120, 'ISM4212, ISM4402', ''),

('S108', 'Sophia Chen', 'Marketing', 3.65,
 45, 120, 'MAR3023, QMB3200', ''),

('S109', 'Daniel Rivera', 'Finance', 2.45,
 81, 120, 'FIN3403, QMB3200', ''),

('S110', 'Suhani Patel', 'Business Analytics', 3.92,
 114, 120, 'ISM4212, ISM4402', '');

-- Populate course catalog
INSERT OR IGNORE INTO courses
(course_id, course_name, credits, prerequisite,
 schedule, available_seats)
VALUES
('ISM3232', 'Business Application Development',
 3, 'None', 'Monday 10:00 AM', 15),

('ISM4212', 'Database Design and Administration',
 3, 'ISM3232', 'Tuesday 2:00 PM', 8),

('ISM4402', 'Business Intelligence',
 3, 'ISM4212', 'Wednesday 11:00 AM', 12),

('FIN3403', 'Principles of Finance',
 3, 'None', 'Thursday 9:00 AM', 20),

('MAR3023', 'Principles of Marketing',
 3, 'None', 'Monday 1:00 PM', 0),

('QMB3200', 'Business Analytics',
 3, 'None', 'Friday 10:00 AM', 10);
