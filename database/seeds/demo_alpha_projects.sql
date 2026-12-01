-- Datos de demostración para análisis del equipo Alpha.
-- Son idempotentes: puede ejecutarse más de una vez sin duplicar proyectos.
-- No modifica usuarios ni proyectos que ya existían.

BEGIN;

-- Tres productos ficticios con contextos de negocio distintos.
INSERT INTO project (name, description, project_type, settings)
SELECT v.name, v.description, v.project_type, '{"seed":"demo-alpha","currency":"COP"}'::jsonb
FROM (VALUES
  ('EcoRuta Logística', 'Plataforma para planificar entregas urbanas sostenibles, hacer seguimiento de rutas y avisar al cliente.', 'web'),
  ('HabiSalud', 'Servicio de teleorientación para que pacientes y profesionales gestionen consultas no urgentes y seguimientos.', 'web'),
  ('CampusConecta', 'Portal de acompañamiento académico con tutorías, alertas de riesgo y recursos para estudiantes universitarios.', 'web')
) AS v(name, description, project_type)
WHERE NOT EXISTS (SELECT 1 FROM project p WHERE p.name = v.name);

-- Los cuatro miembros del equipo Alpha participan en todos los proyectos.
INSERT INTO team_project (team_id, project_id)
SELECT t.id, p.id
FROM team t CROSS JOIN project p
WHERE t.name = 'Alpha' AND p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
ON CONFLICT (team_id, project_id) DO NOTHING;

INSERT INTO project_member (project_id, user_id, role_in_project)
SELECT p.id, tm.user_id,
       CASE tm.role
         WHEN 'product_owner' THEN 'product_owner'
         WHEN 'scrum_master' THEN 'scrum_master'
         ELSE 'developer'
       END
FROM project p
JOIN team_project tp ON tp.project_id = p.id
JOIN team t ON t.id = tp.team_id AND t.name = 'Alpha'
JOIN team_member tm ON tm.team_id = t.id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
ON CONFLICT (project_id, user_id) DO NOTHING;

INSERT INTO epic (project_id, title, description)
SELECT p.id, v.title, v.description
FROM (VALUES
  ('EcoRuta Logística', 'Planificación de rutas', 'Optimizar recorridos, capacidad y horario de entrega.'),
  ('EcoRuta Logística', 'Experiencia del destinatario', 'Dar visibilidad y control al cliente durante la entrega.'),
  ('HabiSalud', 'Atención y agenda clínica', 'Facilitar la solicitud, asignación y preparación de consultas.'),
  ('HabiSalud', 'Seguimiento del paciente', 'Acompañar el plan de cuidado y detectar alertas tempranas.'),
  ('CampusConecta', 'Tutorías y acompañamiento', 'Conectar estudiantes con tutores y hacer seguimiento de las sesiones.'),
  ('CampusConecta', 'Alertas académicas', 'Identificar riesgo académico y orientar acciones de apoyo.')
) AS v(project_name, title, description)
JOIN project p ON p.name = v.project_name
WHERE NOT EXISTS (
  SELECT 1 FROM epic e WHERE e.project_id = p.id AND e.title = v.title
);

-- Backlog final: seis historias por producto, todas clasificadas, estimadas y priorizadas.
INSERT INTO user_story (epic_id, assignee_id, role, need, benefit, acceptance_criteria, story_type, status)
SELECT e.id, assignee.id, 'usuario', v.need, v.benefit,
       ARRAY['La información se valida antes de guardarse.', 'La persona recibe una confirmación clara.', 'La acción queda disponible desde dispositivos móviles.'],
       'Tradicional', 'approved'
FROM (VALUES
  ('EcoRuta Logística', 'Planificación de rutas', 1, 'planificar una ruta diaria considerando capacidad y zonas', 'reducir kilómetros recorridos y retrasos'),
  ('EcoRuta Logística', 'Planificación de rutas', 2, 'ver el estado de cada vehículo en el mapa', 'reasignar entregas ante una novedad'),
  ('EcoRuta Logística', 'Planificación de rutas', 3, 'registrar ventanas horarias de entrega', 'evitar visitas fallidas'),
  ('EcoRuta Logística', 'Experiencia del destinatario', 4, 'recibir un enlace de seguimiento de mi pedido', 'saber cuándo llegará sin llamar a soporte'),
  ('EcoRuta Logística', 'Experiencia del destinatario', 5, 'confirmar la entrega con evidencia fotográfica', 'resolver reclamaciones con trazabilidad'),
  ('EcoRuta Logística', 'Experiencia del destinatario', 6, 'calificar mi experiencia de entrega', 'ayudar a mejorar el servicio'),
  ('HabiSalud', 'Atención y agenda clínica', 1, 'solicitar una teleorientación según mi necesidad', 'recibir atención adecuada sin desplazamientos'),
  ('HabiSalud', 'Atención y agenda clínica', 2, 'ver horarios disponibles de profesionales', 'elegir una cita conveniente'),
  ('HabiSalud', 'Atención y agenda clínica', 3, 'completar un cuestionario previo a la consulta', 'aprovechar mejor el tiempo clínico'),
  ('HabiSalud', 'Seguimiento del paciente', 4, 'consultar mi plan de cuidado después de la orientación', 'cumplir recomendaciones con claridad'),
  ('HabiSalud', 'Seguimiento del paciente', 5, 'recibir recordatorios de seguimiento', 'no olvidar controles importantes'),
  ('HabiSalud', 'Seguimiento del paciente', 6, 'reportar una señal de alerta', 'recibir orientación oportuna'),
  ('CampusConecta', 'Tutorías y acompañamiento', 1, 'reservar una tutoría con disponibilidad real', 'recibir apoyo académico a tiempo'),
  ('CampusConecta', 'Tutorías y acompañamiento', 2, 'ver el perfil y área de experiencia de un tutor', 'elegir mejor a quién pedir ayuda'),
  ('CampusConecta', 'Tutorías y acompañamiento', 3, 'registrar acuerdos al finalizar una tutoría', 'dar continuidad a mi proceso'),
  ('CampusConecta', 'Alertas académicas', 4, 'recibir una alerta cuando mi desempeño requiera atención', 'actuar antes de reprobar una asignatura'),
  ('CampusConecta', 'Alertas académicas', 5, 'ver recursos recomendados para una asignatura', 'reforzar los temas con mayor dificultad'),
  ('CampusConecta', 'Alertas académicas', 6, 'hacer seguimiento a mi plan de mejora', 'conocer mi avance y próximos pasos')
) AS v(project_name, epic_title, sequence, need, benefit)
JOIN project p ON p.name = v.project_name
JOIN epic e ON e.project_id = p.id AND e.title = v.epic_title
JOIN LATERAL (
  SELECT tm.user_id AS id FROM team_member tm JOIN team t ON t.id = tm.team_id
  WHERE t.name = 'Alpha' ORDER BY tm.user_id OFFSET ((v.sequence - 1) % 4) LIMIT 1
) assignee ON true
WHERE NOT EXISTS (SELECT 1 FROM user_story s WHERE s.epic_id = e.id AND s.need = v.need);

INSERT INTO classification (story_id, type, justification)
SELECT s.id, 'Tradicional', 'Historia de producto con reglas de negocio, interfaz y validación por el equipo.'
FROM user_story s JOIN epic e ON e.id = s.epic_id JOIN project p ON p.id = e.project_id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
  AND NOT EXISTS (SELECT 1 FROM classification c WHERE c.story_id = s.id);

INSERT INTO estimation (story_id, effort, uncertainty, factors, questions, confidence, story_points, needs_spike)
SELECT s.id,
       CASE numbered.position WHEN 1 THEN 4.0 WHEN 2 THEN 6.0 WHEN 3 THEN 5.0 WHEN 4 THEN 7.0 WHEN 5 THEN 4.0 ELSE 6.0 END,
       CASE numbered.position WHEN 4 THEN 3.0 ELSE 2.0 END,
       '[{"key":"complejidad","value":3,"justification":"Integración y validaciones conocidas"},{"key":"dependencias","value":2,"justification":"Dependencias internas disponibles"}]'::jsonb,
       '[]'::jsonb, 'alta',
       CASE numbered.position WHEN 1 THEN 5 WHEN 2 THEN 8 WHEN 3 THEN 8 WHEN 4 THEN 8 WHEN 5 THEN 5 ELSE 8 END,
       false
FROM (
  SELECT s.id, row_number() OVER (PARTITION BY p.id ORDER BY s.id) AS position
  FROM user_story s JOIN epic e ON e.id = s.epic_id JOIN project p ON p.id = e.project_id
  WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
) numbered JOIN user_story s ON s.id = numbered.id
WHERE NOT EXISTS (SELECT 1 FROM estimation est WHERE est.story_id = s.id);

INSERT INTO prioritization (story_id, method, score, priority, factors, moscow, moscow_justification, questions, confidence)
SELECT s.id, 'WSJF', (100 - numbered.position * 7)::numeric, numbered.position,
       '[{"key":"valor_negocio","value":5,"justification":"Aporta al objetivo medible del producto"},{"key":"urgencia","value":4,"justification":"Necesario para el siguiente incremento"}]'::jsonb,
       CASE WHEN numbered.position <= 3 THEN 'Must' WHEN numbered.position <= 5 THEN 'Should' ELSE 'Could' END,
       'Priorización de demostración basada en valor, urgencia y tamaño.', '[]'::jsonb, 'alta'
FROM (
  SELECT s.id, row_number() OVER (PARTITION BY p.id ORDER BY s.id) AS position
  FROM user_story s JOIN epic e ON e.id = s.epic_id JOIN project p ON p.id = e.project_id
  WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
) numbered JOIN user_story s ON s.id = numbered.id
WHERE NOT EXISTS (SELECT 1 FROM prioritization pr WHERE pr.story_id = s.id);

-- Las cinco etapas del pipeline se dejan aprobadas para habilitar reportes y backlog final.
INSERT INTO pipeline_run (project_id, status, current_stage)
SELECT p.id, 'completed', 6 FROM project p
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
  AND NOT EXISTS (SELECT 1 FROM pipeline_run r WHERE r.project_id = p.id);

INSERT INTO pipeline_stage (run_id, stage_number, status)
SELECT r.id, n.stage_number, 'completed'
FROM pipeline_run r JOIN project p ON p.id = r.project_id
CROSS JOIN generate_series(1, 5) AS n(stage_number)
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
ON CONFLICT (run_id, stage_number) DO UPDATE SET status = EXCLUDED.status;

INSERT INTO hitl_validation (stage_id, user_id, decision, changes, validated_at)
SELECT ps.id, '621e913a-032d-4d24-92d3-45708725b803', 'approved',
       'Validación de datos de demostración.', now() - ((6 - ps.stage_number) * interval '2 days')
FROM pipeline_stage ps JOIN pipeline_run r ON r.id = ps.run_id JOIN project p ON p.id = r.project_id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
  AND NOT EXISTS (SELECT 1 FROM hitl_validation h WHERE h.stage_id = ps.id AND h.decision = 'approved');

INSERT INTO sprint (id, project_id, number, goal, start_date, end_date, status, committed_points)
SELECT gen_random_uuid(), p.id, v.number, v.goal, v.start_date, v.end_date, v.status, v.points
FROM (VALUES
  (1, 'Entregar el flujo mínimo de mayor valor.', DATE '2026-10-05', DATE '2026-10-16', 'closed', 13),
  (2, 'Validar la experiencia con usuarios piloto.', DATE '2026-10-19', DATE '2026-10-30', 'closed', 16),
  (3, 'Preparar el incremento para la siguiente demostración.', DATE '2026-11-16', DATE '2026-11-27', 'active', 21)
) AS v(number, goal, start_date, end_date, status, points)
JOIN project p ON p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
ON CONFLICT (project_id, number) DO NOTHING;

-- Asigna historias a sprints; la cuarta se trasladó tras no superar la revisión del Sprint 2.
INSERT INTO sprint_item (id, sprint_id, story_id, story_points, board_status, review_result, carried_over, started_at, done_at)
SELECT gen_random_uuid(), sp.id, ranked.id,
       CASE ranked.position WHEN 1 THEN 5 WHEN 2 THEN 8 WHEN 3 THEN 8 WHEN 4 THEN 8 WHEN 5 THEN 5 ELSE 8 END,
       CASE WHEN sp.number < 3 THEN 'done' WHEN ranked.position = 4 THEN 'review' WHEN ranked.position = 5 THEN 'in_progress' ELSE 'todo' END,
       CASE WHEN sp.number = 1 THEN 'accepted' WHEN sp.number = 2 AND ranked.position = 3 THEN 'accepted' WHEN sp.number = 2 THEN 'rejected' ELSE NULL END,
       (sp.number = 3 AND ranked.position = 4),
       CASE WHEN sp.number < 3 THEN sp.start_date + interval '2 days' WHEN ranked.position IN (4,5) THEN sp.start_date + interval '2 days' ELSE NULL END,
       CASE WHEN sp.number = 1 THEN sp.start_date + interval '7 days' WHEN sp.number = 2 THEN sp.start_date + interval '8 days' ELSE NULL END
FROM (
  SELECT s.id, p.id AS project_id, row_number() OVER (PARTITION BY p.id ORDER BY s.id) AS position
  FROM user_story s JOIN epic e ON e.id = s.epic_id JOIN project p ON p.id = e.project_id
  WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
) ranked
JOIN sprint sp ON sp.project_id = ranked.project_id
  AND ((sp.number = 1 AND ranked.position IN (1,2)) OR (sp.number = 2 AND ranked.position IN (3,4)) OR (sp.number = 3 AND ranked.position IN (4,5,6)))
ON CONFLICT (sprint_id, story_id) DO NOTHING;

-- Eventos suficientes para burndown, WIP y tiempo de ciclo.
INSERT INTO sprint_item_event (id, sprint_item_id, from_status, to_status, changed_by, changed_at)
SELECT gen_random_uuid(), si.id, 'todo', 'in_progress', '621e913a-032d-4d24-92d3-45708725b803', COALESCE(si.started_at, sp.start_date + interval '2 days')
FROM sprint_item si JOIN sprint sp ON sp.id = si.sprint_id
JOIN project p ON p.id = sp.project_id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
  AND si.started_at IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM sprint_item_event ev WHERE ev.sprint_item_id = si.id AND ev.to_status = 'in_progress');

INSERT INTO sprint_item_event (id, sprint_item_id, from_status, to_status, changed_by, changed_at)
SELECT gen_random_uuid(), si.id, 'in_progress', CASE WHEN si.review_result = 'rejected' THEN 'review' ELSE 'done' END,
       '621e913a-032d-4d24-92d3-45708725b803', COALESCE(si.done_at, now())
FROM sprint_item si JOIN sprint sp ON sp.id = si.sprint_id JOIN project p ON p.id = sp.project_id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND sp.status = 'closed'
  AND NOT EXISTS (SELECT 1 FROM sprint_item_event ev WHERE ev.sprint_item_id = si.id AND ev.to_status IN ('review','done'));

-- Ceremonias: planning, daily activo, review y retrospectiva de los sprints cerrados.
INSERT INTO ceremony (id, sprint_id, type, held_on, notes, created_by)
SELECT gen_random_uuid(), sp.id, 'planning', sp.start_date, 'Objetivo, capacidad y compromiso acordados por Alpha.', '621e913a-032d-4d24-92d3-45708725b803'
FROM sprint sp JOIN project p ON p.id = sp.project_id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta')
ON CONFLICT (sprint_id, type, held_on) DO NOTHING;

INSERT INTO ceremony (id, sprint_id, type, held_on, notes, created_by)
SELECT gen_random_uuid(), sp.id, 'daily', DATE '2026-11-24', 'Seguimiento de avance, impedimentos y coordinación del día.', '621e913a-032d-4d24-92d3-45708725b803'
FROM sprint sp JOIN project p ON p.id = sp.project_id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND sp.status = 'active'
ON CONFLICT (sprint_id, type, held_on) DO NOTHING;

INSERT INTO ceremony (id, sprint_id, type, held_on, notes, created_by)
SELECT gen_random_uuid(), sp.id, c.type, sp.end_date, c.notes, '621e913a-032d-4d24-92d3-45708725b803'
FROM sprint sp JOIN project p ON p.id = sp.project_id
CROSS JOIN (VALUES ('review', 'Se aceptó el incremento y se registraron ajustes de experiencia.'), ('retro', 'El equipo acordó reducir WIP y anticipar validaciones.')) AS c(type, notes)
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND sp.status = 'closed'
ON CONFLICT (sprint_id, type, held_on) DO NOTHING;

INSERT INTO daily_entry (id, ceremony_id, user_id, yesterday, today, blockers, mood)
SELECT gen_random_uuid(), c.id, tm.user_id, 'Avancé en la historia priorizada.', 'Continuaré con validaciones y coordinación.',
       CASE WHEN tm.role = 'developer' THEN NULL ELSE 'Esperando confirmación de una decisión de negocio.' END,
       CASE WHEN tm.role = 'scrum_master' THEN 5 ELSE 4 END
FROM ceremony c JOIN sprint sp ON sp.id = c.sprint_id JOIN project p ON p.id = sp.project_id
JOIN team t ON t.name = 'Alpha' JOIN team_member tm ON tm.team_id = t.id
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND c.type = 'daily'
ON CONFLICT (ceremony_id, user_id) DO NOTHING;

INSERT INTO retro_item (id, ceremony_id, category, text, owner_id, done)
SELECT gen_random_uuid(), c.id, v.category, v.text, '621e913a-032d-4d24-92d3-45708725b803', v.done
FROM ceremony c JOIN sprint sp ON sp.id = c.sprint_id JOIN project p ON p.id = sp.project_id
CROSS JOIN (VALUES ('went_well', 'La definición de terminado evitó retrabajo.', true), ('to_improve', 'Validar antes las dependencias externas.', false), ('action', 'Limitar historias en progreso a dos por persona.', false)) AS v(category, text, done)
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND c.type = 'retro'
  AND NOT EXISTS (SELECT 1 FROM retro_item ri WHERE ri.ceremony_id = c.id AND ri.text = v.text);

INSERT INTO health_score (id, ceremony_id, user_id, dimension, score)
SELECT gen_random_uuid(), c.id, tm.user_id, d.dimension, d.score
FROM ceremony c JOIN sprint sp ON sp.id = c.sprint_id JOIN project p ON p.id = sp.project_id
JOIN team t ON t.name = 'Alpha' JOIN team_member tm ON tm.team_id = t.id
CROSS JOIN (VALUES ('colaboracion', 4), ('carga_trabajo', 3), ('claridad_objetivos', 4), ('motivacion', 4), ('calidad_tecnica', 4)) AS d(dimension, score)
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND c.type = 'retro'
ON CONFLICT (ceremony_id, user_id, dimension) DO NOTHING;

INSERT INTO defect (id, sprint_id, story_id, title, severity, escaped, created_at, resolved_at)
SELECT gen_random_uuid(), sp.id, si.story_id,
       CASE WHEN sp.status = 'active' THEN 'Validación pendiente al guardar cambios' ELSE 'Regla de validación detectada en pruebas de integración' END,
       CASE WHEN sp.status = 'active' THEN 'media' ELSE 'baja' END,
       false, sp.start_date + interval '5 days', CASE WHEN sp.status = 'closed' THEN sp.end_date - interval '1 day' ELSE NULL END
FROM sprint sp JOIN project p ON p.id = sp.project_id
JOIN LATERAL (SELECT story_id FROM sprint_item WHERE sprint_id = sp.id ORDER BY story_points DESC LIMIT 1) si ON true
WHERE p.name IN ('EcoRuta Logística', 'HabiSalud', 'CampusConecta') AND sp.number IN (2,3)
  AND NOT EXISTS (SELECT 1 FROM defect d WHERE d.sprint_id = sp.id);

COMMIT;
