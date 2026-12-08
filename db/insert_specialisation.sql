-- =====================================================================
-- insert_specialisation.sql
-- Sample / seed data for demo. Run after alter_specialisation.sql
-- =====================================================================
USE academic_erp;

INSERT INTO courses (course_code, name, description, year, term, faculty, credits, capacity) VALUES
('CS501', 'Design and Analysis of Algorithms', 'Algorithm design paradigms and complexity analysis',        1, 'Monsoon', 'Dr. Meera Nair',     4, 60),
('CS502', 'Theory of Computation',             'Automata, computability and complexity classes',           1, 'Monsoon', 'Dr. Arjun Rao',      4, 50),
('CS503', 'Operating Systems',                 'Processes, memory management, file systems',               1, 'Spring',  'Dr. Kavita Sharma',  4, 60),
('CS504', 'Computer Networks',                 'Layered architecture, TCP/IP, routing',                    2, 'Spring',  'Dr. Rahul Verma',    3, 55),
('CS505', 'Distributed Systems',               'Consensus, replication, fault tolerance',                  2, 'Monsoon', 'Dr. Suresh Iyer',    4, 45),
('CS601', 'Machine Learning',                  'Supervised and unsupervised learning',                     1, 'Monsoon', 'Dr. Ananya Das',     4, 70),
('CS602', 'Deep Learning',                     'Neural networks, CNNs, transformers',                      2, 'Spring',  'Dr. Ananya Das',     4, 50),
('CS603', 'Data Mining',                       'Pattern discovery, clustering, association rules',         2, 'Monsoon', 'Dr. Vikram Singh',   3, 55),
('CS604', 'Big Data Analytics',                'Hadoop, Spark and large scale data processing',            2, 'Spring',  'Dr. Vikram Singh',   3, 50),
('CS701', 'Enterprise Software Development',   'Layered architecture, ORM, REST, security',                1, 'Spring',  'Dr. Pooja Menon',    4, 65),
('CS702', 'Software Testing',                  'Unit, integration and system testing strategies',          2, 'Monsoon', 'Dr. Pooja Menon',    3, 55),
('CS703', 'Software Architecture',             'Architectural styles and design patterns',                 2, 'Spring',  'Dr. Rohan Gupta',    3, 50);

INSERT INTO specialisation (code, name, description, year, credits_required) VALUES
('TS', 'Theory & Systems',       'Algorithms, computation theory, operating systems and distributed systems', 2, 20),
('DS', 'Data Science',           'Machine learning, data mining and large scale analytics',                  2, 20),
('SE', 'Software Engineering',   'Enterprise application development, testing and architecture',             2, 20);

INSERT INTO specialisation_course (specialisation_id, course_id)
SELECT s.specialisation_id, c.course_id
FROM specialisation s JOIN courses c
  ON (s.code = 'TS' AND c.course_code IN ('CS501','CS502','CS503','CS504','CS505'))
  OR (s.code = 'DS' AND c.course_code IN ('CS601','CS602','CS603','CS604'))
  OR (s.code = 'SE' AND c.course_code IN ('CS701','CS702','CS703'));
