-- seed.sql
-- Run schema.sql before this file.

SET search_path TO prja, public;

INSERT INTO users (name, email)
VALUES
    ('Nikhil', 'nikhil@example.com'),
    ('Demo User', 'demo@example.com')
ON CONFLICT (email) DO NOTHING;

INSERT INTO projects (user_id, name, description)
SELECT id, 'Backend Engineering', 'Learning backend engineering, LangGraph and AI application development.'
FROM users
WHERE email = 'nikhil@example.com'
  AND NOT EXISTS (
      SELECT 1 FROM projects
      WHERE name = 'Backend Engineering'
        AND user_id = users.id
  );

INSERT INTO projects (user_id, name, description)
SELECT id, 'AI Research', 'Experiments with LangChain, LangGraph and RAG.'
FROM users
WHERE email = 'nikhil@example.com'
  AND NOT EXISTS (
      SELECT 1 FROM projects
      WHERE name = 'AI Research'
        AND user_id = users.id
  );

INSERT INTO documents (project_id, title, content, source)
SELECT p.id,
       'FastAPI Notes',
       'FastAPI is a Python web framework commonly used for building APIs. It supports request validation, type hints and automatic API documentation.',
       'seed'
FROM projects p
JOIN users u ON u.id = p.user_id
WHERE u.email = 'nikhil@example.com'
  AND p.name = 'Backend Engineering'
  AND NOT EXISTS (
      SELECT 1 FROM documents d
      WHERE d.project_id = p.id AND d.title = 'FastAPI Notes'
  );

INSERT INTO documents (project_id, title, content, source)
SELECT p.id,
       'LangGraph Notes',
       'LangGraph is a framework for building stateful workflows and agentic applications using nodes, edges and shared state.',
       'seed'
FROM projects p
JOIN users u ON u.id = p.user_id
WHERE u.email = 'nikhil@example.com'
  AND p.name = 'AI Research'
  AND NOT EXISTS (
      SELECT 1 FROM documents d
      WHERE d.project_id = p.id AND d.title = 'LangGraph Notes'
  );

INSERT INTO research_sessions (project_id, question, status)
SELECT p.id,
       'What is FastAPI?',
       'created'
FROM projects p
JOIN users u ON u.id = p.user_id
WHERE u.email = 'nikhil@example.com'
  AND p.name = 'Backend Engineering'
  AND NOT EXISTS (
      SELECT 1 FROM research_sessions rs
      WHERE rs.project_id = p.id
        AND rs.question = 'What is FastAPI?'
  );

INSERT INTO messages (session_id, role, content)
SELECT rs.id, 'user', 'What is FastAPI?'
FROM research_sessions rs
JOIN projects p ON p.id = rs.project_id
WHERE rs.question = 'What is FastAPI?'
  AND p.name = 'Backend Engineering'
  AND NOT EXISTS (
      SELECT 1 FROM messages m
      WHERE m.session_id = rs.id
        AND m.role = 'user'
        AND m.content = 'What is FastAPI?'
  );
