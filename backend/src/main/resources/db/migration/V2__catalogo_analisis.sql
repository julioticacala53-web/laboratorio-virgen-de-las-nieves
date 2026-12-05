-- Catálogo inicial (precios referenciales; el laboratorio los actualiza desde el panel de administrador)
INSERT INTO analisis (codigo, nombre, categoria, precio, entrega, preparacion, ayuno_horas, requiere_orden) VALUES
('HEMO', 'Hemograma completo',               'Hematología',   25.00, 'Mismo día', 'No requiere ayuno', 0, FALSE),
('GLU',  'Glucosa en ayunas',                'Bioquímica',    12.00, 'Mismo día', 'Ayuno de 8 horas', 8, FALSE),
('LIP',  'Perfil lipídico',                  'Bioquímica',    45.00, '24 horas',  'Ayuno de 12 horas', 12, FALSE),
('ORI',  'Examen completo de orina',         'Uroanálisis',   15.00, 'Mismo día', 'Primera orina de la mañana', 0, FALSE),
('TIR',  'Perfil tiroideo (TSH, T4 libre)',  'Hormonas',      70.00, '48 horas',  'No requiere ayuno', 0, TRUE),
('HBA',  'Hemoglobina glicosilada (HbA1c)',  'Bioquímica',    40.00, '24 horas',  'No requiere ayuno', 0, FALSE),
('HEP',  'Perfil hepático',                  'Bioquímica',    55.00, '24 horas',  'Ayuno de 8 horas', 8, FALSE),
('PCR',  'Proteína C reactiva',              'Inmunología',   30.00, 'Mismo día', 'No requiere ayuno', 0, FALSE),
('GRP',  'Grupo sanguíneo y factor Rh',      'Hematología',   18.00, 'Mismo día', 'No requiere ayuno', 0, FALSE),
('PAR',  'Parasitológico seriado',           'Microbiología', 28.00, '72 horas',  'Tres muestras en días distintos', 0, FALSE),
('HCG',  'Prueba de embarazo (β-HCG)',       'Hormonas',      35.00, 'Mismo día', 'No requiere ayuno', 0, FALSE),
('URO',  'Urocultivo con antibiograma',      'Microbiología', 60.00, '72 horas',  'Primera orina en frasco estéril', 0, TRUE);

-- Parámetros de cada análisis (valores de referencia para adultos)
INSERT INTO analisis_parametro (analisis_id, orden, nombre, unidad, ref_min, ref_max)
SELECT a.id, p.orden, p.nombre, p.unidad, p.ref_min, p.ref_max
FROM (VALUES
    ('HEMO', 1, 'Hemoglobina',            'g/dL',     12.0,  17.5),
    ('HEMO', 2, 'Hematocrito',            '%',        36,    52),
    ('HEMO', 3, 'Leucocitos',             '×10³/µL',  4.5,   11.0),
    ('HEMO', 4, 'Neutrófilos',            '%',        40,    70),
    ('HEMO', 5, 'Linfocitos',             '%',        20,    40),
    ('HEMO', 6, 'Plaquetas',              '×10³/µL',  150,   450),
    ('GLU',  1, 'Glucosa en ayunas',      'mg/dL',    70,    100),
    ('LIP',  1, 'Colesterol total',       'mg/dL',    NULL,  200),
    ('LIP',  2, 'Triglicéridos',          'mg/dL',    NULL,  150),
    ('LIP',  3, 'HDL',                    'mg/dL',    40,    NULL),
    ('LIP',  4, 'LDL',                    'mg/dL',    NULL,  130),
    ('ORI',  1, 'pH',                     '-',        5.0,   8.0),
    ('ORI',  2, 'Densidad',               '-',        1.005, 1.030),
    ('ORI',  3, 'Leucocitos (sedimento)', 'por campo', 0,    5),
    ('ORI',  4, 'Hematíes (sedimento)',   'por campo', 0,    3),
    ('TIR',  1, 'TSH',                    'µUI/mL',   0.4,   4.0),
    ('TIR',  2, 'T4 libre',               'ng/dL',    0.8,   1.8),
    ('HBA',  1, 'Hemoglobina glicosilada','%',        4.0,   5.6),
    ('HEP',  1, 'TGO (AST)',              'U/L',      NULL,  40),
    ('HEP',  2, 'TGP (ALT)',              'U/L',      NULL,  41),
    ('HEP',  3, 'Bilirrubina total',      'mg/dL',    0.2,   1.2),
    ('HEP',  4, 'Fosfatasa alcalina',     'U/L',      40,    129),
    ('HEP',  5, 'Albúmina',               'g/dL',     3.5,   5.2),
    ('PCR',  1, 'Proteína C reactiva',    'mg/L',     NULL,  5),
    ('GRP',  1, 'Factor Rh (1 = positivo)', '-',      NULL,  NULL),
    ('PAR',  1, 'Quistes/huevos por muestra (0 = negativo)', 'N°', 0, 0),
    ('HCG',  1, 'β-HCG',                  'mUI/mL',   NULL,  5),
    ('URO',  1, 'Recuento de colonias',   'UFC/mL',   NULL,  100000)
) AS p(codigo, orden, nombre, unidad, ref_min, ref_max)
JOIN analisis a ON a.codigo = p.codigo;
