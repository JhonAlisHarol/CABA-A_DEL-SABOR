-- ==========================================================
-- ESQUEMA POSTGRESQL PARA STREAMLIT CLOUD + SUPABASE
-- ==========================================================

CREATE TABLE IF NOT EXISTS catalogo (
    id SERIAL PRIMARY KEY,
    nombre TEXT UNIQUE NOT NULL,
    categoria TEXT NOT NULL CHECK (categoria IN ('Plato Fuerte', 'Acompañamiento')),
    precio NUMERIC(10, 2) DEFAULT 0.00,
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS clientes (
    id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL,
    telefono TEXT UNIQUE NOT NULL,
    desayuno BOOLEAN DEFAULT FALSE,
    almuerzo BOOLEAN DEFAULT TRUE,
    cena BOOLEAN DEFAULT FALSE,
    activo BOOLEAN DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS programacion (
    id SERIAL PRIMARY KEY,
    fecha DATE NOT NULL,
    turno TEXT NOT NULL CHECK (turno IN ('Desayuno', 'Almuerzo', 'Cena')),
    hora_envio TEXT NOT NULL,
    mensaje_texto TEXT NOT NULL,
    estado TEXT DEFAULT 'Pendiente',
    creado_en TIMESTAMP DEFAULT NOW()
);

-- Precarga de platos y acompañamientos de La Cabaña del Sabor
INSERT INTO catalogo (nombre, categoria, precio) VALUES
    ('Sopa de costilla de res', 'Plato Fuerte', 4.00),
    ('Chivo guisado en coco', 'Plato Fuerte', 6.50),
    ('Costilla de cerdo asada', 'Plato Fuerte', 6.00),
    ('Sierra frita con pulpo a la costeña', 'Plato Fuerte', 7.50),
    ('Carne asada encebollada', 'Plato Fuerte', 6.00),
    ('Pechuga a la plancha en salsa ajillo', 'Plato Fuerte', 6.00),
    ('Bistec picado de res con rabito', 'Plato Fuerte', 6.00),
    ('Chuleta ahumada en salsa navideña', 'Plato Fuerte', 6.00),
    ('Pescado frito bañado en coco', 'Plato Fuerte', 7.00),
    ('Carne ropa vieja', 'Plato Fuerte', 6.00),
    ('Shaumi de combinación con pollo, camarón y carne', 'Plato Fuerte', 6.50),
    ('Pechuga a la plancha', 'Plato Fuerte', 6.00),
    ('Deditos de pescado apanado', 'Plato Fuerte', 6.50),
    ('Chuleta salteada en salsa de miel mostaza', 'Plato Fuerte', 6.00),
    ('Muslo encuentro asado', 'Plato Fuerte', 6.00),
    ('Carne molida a la jardinera', 'Plato Fuerte', 6.00),
    ('Pollo guisado en salsa de coco', 'Plato Fuerte', 6.00),
    ('Arroz blanco de coco', 'Acompañamiento', 0.00),
    ('Arroz blanco', 'Acompañamiento', 0.00),
    ('Arroz con frijoles ojitos negros', 'Acompañamiento', 0.00),
    ('Puré de guineo', 'Acompañamiento', 0.00),
    ('Puré de papa', 'Acompañamiento', 0.00),
    ('Papa salteada en mantequilla', 'Acompañamiento', 0.00),
    ('Ensalada de codito con maíz y pasitas', 'Acompañamiento', 0.00),
    ('Ensalada verde', 'Acompañamiento', 0.00),
    ('Tajadas maduras', 'Acompañamiento', 0.00),
    ('Porotos', 'Acompañamiento', 0.00),
    ('Lentejas', 'Acompañamiento', 0.00),
    ('Patacones', 'Acompañamiento', 0.00),
    ('Yuca al moho', 'Acompañamiento', 0.00),
    ('Papa frita', 'Acompañamiento', 0.00)
ON CONFLICT (nombre) DO NOTHING;

INSERT INTO clientes (nombre, telefono, desayuno, almuerzo, cena) VALUES
    ('Cliente Prueba', '50768266593', TRUE, TRUE, TRUE)
ON CONFLICT (telefono) DO NOTHING;
