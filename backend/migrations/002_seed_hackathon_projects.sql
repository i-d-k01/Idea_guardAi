-- Seed Demo Users (Password for both is: Hackathon@2026)
INSERT INTO users (id, email, full_name, password_hash, role)
VALUES
  ('11111111-1111-1111-1111-111111111111', 'student@iiitsurat.ac.in', 'Amaan Demo Student', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'student'),
  ('22222222-2222-2222-2222-222222222222', 'judge@iiitsurat.ac.in', 'GDG Hackathon Judge', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin')
ON CONFLICT (email) DO NOTHING;
