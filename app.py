import io
import os
import re
import time
from datetime import datetime

import pandas as pd
import psycopg2
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

st.set_page_config(
    page_title="La Cabaña del Sabor - Gestor de Menús",
    page_icon="🍽️",
    layout="wide",
)


def get_conn():
    return psycopg2.connect(st.secrets["DATABASE_URL"])


def cargar_fuente(tamano, negrita=False):
    rutas = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if negrita
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if negrita else "C:/Windows/Fonts/arial.ttf",
    ]
    for ruta in rutas:
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, tamano)
    return ImageFont.load_default()


def generar_imagen_menu_bytes(turno, platos_seleccionados, acomp_seleccionados):
    ancho, alto = 900, 1350
    img = Image.new("RGB", (ancho, alto), color=(43, 25, 16))
    draw = ImageDraw.Draw(img)

    for x in range(0, ancho, 6):
        tono = 43 + (x % 12) - 5
        draw.line([(x, 0), (x, alto)], fill=(tono, 25, 16), width=3)

    draw.rectangle([0, 0, ancho, 175], fill=(26, 15, 10))
    f_marca = cargar_fuente(34, negrita=True)
    f_submarca = cargar_fuente(16, negrita=False)
    f_titulo = cargar_fuente(64, negrita=True)
    f_turno = cargar_fuente(24, negrita=True)

    draw.rectangle([45, 30, 275, 140], outline=(245, 235, 220), width=3)
    draw.text((72, 48), "LA CABAÑA", fill=(255, 255, 255), font=f_marca)
    draw.text((112, 102), "DEL SABOR", fill=(224, 180, 130), font=f_submarca)

    draw.text((340, 35), "Menú", fill=(247, 233, 215), font=f_titulo)
    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    draw.text((345, 115), f"{turno.upper()}  •  {fecha_hoy}", fill=(226, 130, 86), font=f_turno)

    draw.rounded_rectangle([725, 195, 845, 760], radius=25, fill=(176, 86, 56))

    f_plato = cargar_fuente(24, negrita=True)
    f_precio = cargar_fuente(24, negrita=True)
    y = 215

    for plato, precio in platos_seleccionados[:10]:
        texto_plato = plato if len(plato) <= 42 else plato[:39] + "..."
        draw.text((55, y), texto_plato, fill=(255, 255, 255), font=f_plato)
        draw.line([(55, y + 36), (710, y + 36)], fill=(150, 120, 100), width=1)
        draw.text((748, y), f"{float(precio):.2f}", fill=(255, 255, 255), font=f_precio)
        y += 54

    y_acomp = max(y + 25, 785)
    f_sec_acomp = cargar_fuente(42, negrita=False)
    f_acomp = cargar_fuente(23, negrita=True)

    draw.text((55, y_acomp), "Acompañamientos", fill=(247, 233, 215), font=f_sec_acomp)
    y_acomp += 60

    for idx, acomp in enumerate(acomp_seleccionados[:12]):
        col_x = 55 if idx < 6 else 470
        fila_y = y_acomp + (idx % 6) * 42
        draw.text((col_x, fila_y), f"• {acomp}", fill=(255, 255, 255), font=f_acomp)

    draw.rectangle([0, 1185, ancho, alto], fill=(20, 12, 8))
    f_tel = cargar_fuente(38, negrita=True)
    f_dir = cargar_fuente(22, negrita=True)

    draw.text((55, 1205), "Tel: 6826-6593  (WhatsApp)", fill=(255, 255, 255), font=f_tel)
    draw.ellipse([660, 1203, 712, 1255], fill=(37, 211, 102))
    draw.text((675, 1212), "W", fill=(255, 255, 255), font=f_plato)

    draw.text(
        (55, 1278),
        "Calle 12 entre Santa Isabel y Meléndez, frente a la policía",
        fill=(240, 230, 220),
        font=f_dir,
    )

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer.getvalue()


def ejecutar_envio_simulado(id_prog, turno):
    col_turno = turno.lower()
    conn = get_conn()
    df_clientes = pd.read_sql_query(
        f"SELECT nombre, telefono FROM clientes WHERE activo = TRUE AND {col_turno} = TRUE",
        conn,
    )

    if df_clientes.empty:
        st.warning(f"No hay clientes activos para {turno}.")
        conn.close()
        return

    barra = st.progress(0)
    log_box = st.empty()
    total = len(df_clientes)

    for i, row in df_clientes.iterrows():
        nombre = row["nombre"]
        telefono = row["telefono"]
        log_box.info(f"📤 Enviando mensaje individual a **{nombre}** (`+{telefono}`)...")
        time.sleep(0.4)
        barra.progress((i + 1) / total)

    cur = conn.cursor()
    cur.execute("UPDATE programacion SET estado = 'Enviado' WHERE id = %s", (id_prog,))
    conn.commit()
    cur.close()
    conn.close()
    log_box.success(f"✅ Envío completado a {total} contactos sin crear grupos.")


st.title("🍽️ La Cabaña del Sabor — Gestor de Menú")
st.caption("Conectado a Supabase y desplegado en Streamlit.")

try:
    conn_test = get_conn()
    conn_test.close()
except Exception as e:
    st.error(f"Error de conexión con Supabase: {e}")
    st.info("Verifica DATABASE_URL en Settings → Secrets de Streamlit.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs([
    "1️⃣ Armar Menú del Día",
    "2️⃣ Programación",
    "3️⃣ Catálogo",
    "4️⃣ Contactos WhatsApp",
])

with tab1:
    conn = get_conn()
    df_platos = pd.read_sql_query(
        "SELECT * FROM catalogo WHERE categoria='Plato Fuerte' AND activo=TRUE ORDER BY nombre",
        conn,
    )
    df_acomp = pd.read_sql_query(
        "SELECT * FROM catalogo WHERE categoria='Acompañamiento' AND activo=TRUE ORDER BY nombre",
        conn,
    )
    conn.close()

    col_izq, col_der = st.columns([1.3, 1])

    with col_izq:
        st.subheader("Configuración del Menú")
        c1, c2 = st.columns(2)
        turno = c1.selectbox("Turno", ["Desayuno", "Almuerzo", "Cena"], index=1)
        horas_default = {"Desayuno": "06:30", "Almuerzo": "10:30", "Cena": "16:30"}
        hora_envio = c2.text_input("Hora de envío (HH:MM)", value=horas_default[turno])

        st.markdown("**Platos Fuertes de hoy:**")
        platos_elegidos = []
        for _, row in df_platos.iterrows():
            c_chk, c_pre = st.columns([3, 1])
            marcado = c_chk.checkbox(row["nombre"], key=f"pf_{row['id']}")
            precio_dia = c_pre.number_input(
                "Precio $",
                value=float(row["precio"]),
                step=0.50,
                key=f"pr_{row['id']}",
                label_visibility="collapsed",
            )
            if marcado:
                platos_elegidos.append((row["nombre"], precio_dia))

        st.markdown("**Acompañamientos de hoy:**")
        acomp_elegidos = st.multiselect(
            "Selecciona acompañamientos",
            options=df_acomp["nombre"].tolist(),
            default=["Arroz blanco", "Ensalada verde", "Tajadas maduras", "Patacones"],
        )

    with col_der:
        st.subheader("Vista Previa")
        if st.button("🎨 Generar Imagen y Guardar en Supabase", type="primary", use_container_width=True):
            if not re.match(r"^([01]\d|2[0-3]):[0-5]\d$", hora_envio.strip()):
                st.error("La hora debe tener formato HH:MM (ej. 06:30, 10:30, 16:30).")
            elif not platos_elegidos:
                st.error("Selecciona al menos un plato fuerte.")
            else:
                img_bytes = generar_imagen_menu_bytes(turno, platos_elegidos, acomp_elegidos)
                lineas_platos = "\n".join([f"• {p} — *${pr:.2f}*" for p, pr in platos_elegidos])
                lineas_acomp = ", ".join(acomp_elegidos) if acomp_elegidos else "Consultar disponibilidad"
                mensaje_wa = (
                    f"🍽️ *MENÚ DE {turno.upper()} — LA CABAÑA DEL SABOR*\n\n"
                    f"*Platos del día:*\n{lineas_platos}\n\n"
                    f"*Acompañamientos:* {lineas_acomp}\n\n"
                    f"📲 Pide directo respondiendo este mensaje o al *6826-6593*.\n"
                    f"📍 Calle 12 entre Santa Isabel y Meléndez, frente a la policía."
                )

                conn = get_conn()
                cur = conn.cursor()
                cur.execute(
                    """
                    INSERT INTO programacion (fecha, turno, hora_envio, mensaje_texto, estado)
                    VALUES (%s, %s, %s, %s, 'Pendiente')
                    """,
                    (datetime.now().strftime("%Y-%m-%d"), turno, hora_envio.strip(), mensaje_wa),
                )
                conn.commit()
                cur.close()
                conn.close()

                st.success(f"Menú de {turno} guardado para las {hora_envio.strip()}.")
                st.image(img_bytes, caption="Tarjeta generada", use_container_width=True)
                st.download_button(
                    "⬇️ Descargar Imagen PNG",
                    data=img_bytes,
                    file_name=f"menu_{datetime.now().strftime('%Y-%m-%d')}_{turno.lower()}.png",
                    mime="image/png",
                )
                st.text_area("Texto listo para WhatsApp:", value=mensaje_wa, height=200)

with tab2:
    st.subheader("Menús Guardados en Supabase")
    conn = get_conn()
    df_prog = pd.read_sql_query("SELECT * FROM programacion ORDER BY id DESC", conn)
    conn.close()

    if df_prog.empty:
        st.info("No hay menús registrados todavía.")
    else:
        for _, row in df_prog.iterrows():
            with st.container(border=True):
                c1, c2, c3 = st.columns([2, 1, 1])
                c1.markdown(f"**{row['fecha']} | {row['turno']}** — `{row['hora_envio']}`")
                c2.markdown(f"Estado: **{row['estado']}**")
                if c3.button("🚀 Simular Envío", key=f"env_{row['id']}"):
                    ejecutar_envio_simulado(row["id"], row["turno"])

with tab3:
    st.subheader("Agregar Plato o Acompañamiento")
    with st.form("form_plato", clear_on_submit=True):
        c1, c2, c3 = st.columns([2, 1, 1])
        nombre_p = c1.text_input("Nombre")
        cat_p = c2.selectbox("Categoría", ["Plato Fuerte", "Acompañamiento"])
        precio_p = c3.number_input("Precio $", min_value=0.0, value=6.00, step=0.50)

        if st.form_submit_button("Guardar"):
            if nombre_p.strip():
                nombre_limpio = nombre_p.strip().upper()
                conn = get_conn()
                cur = conn.cursor()
                cur.execute(
                    """
                    INSERT INTO catalogo (nombre, categoria, precio, activo)
                    VALUES (%s, %s, %s, TRUE)
                    ON CONFLICT (nombre) DO UPDATE
                    SET categoria = EXCLUDED.categoria, precio = EXCLUDED.precio, activo = TRUE
                    """,
                    (nombre_limpio, cat_p, precio_p),
                )
                conn.commit()
                cur.close()
                conn.close()
                st.success(f"Guardado: {nombre_limpio}")
                st.rerun()

    conn = get_conn()
    df_cat = pd.read_sql_query("SELECT id, nombre, categoria, precio FROM catalogo ORDER BY categoria, nombre", conn)
    conn.close()
    st.dataframe(df_cat, use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Contactos para Envío Individual")
    with st.form("form_cli", clear_on_submit=True):
        c1, c2, c3, c4, c5 = st.columns([2, 2, 1, 1, 1])
        nom_c = c1.text_input("Nombre")
        tel_c = c2.text_input("Teléfono (ej. 50761234567)")
        d_c = c3.checkbox("Desayuno", value=False)
        a_c = c4.checkbox("Almuerzo", value=True)
        ce_c = c5.checkbox("Cena", value=False)

        if st.form_submit_button("Agregar Contacto"):
            if nom_c.strip() and tel_c.strip():
                nom_limpio = nom_c.strip().upper()
                tel_limpio = re.sub(r"\D", "", tel_c)
                conn = get_conn()
                cur = conn.cursor()
                cur.execute(
                    """
                    INSERT INTO clientes (nombre, telefono, desayuno, almuerzo, cena, activo)
                    VALUES (%s, %s, %s, %s, %s, TRUE)
                    ON CONFLICT (telefono) DO UPDATE
                    SET nombre = EXCLUDED.nombre, desayuno = EXCLUDED.desayuno,
                        almuerzo = EXCLUDED.almuerzo, cena = EXCLUDED.cena, activo = TRUE
                    """,
                    (nom_limpio, tel_limpio, d_c, a_c, ce_c),
                )
                conn.commit()
                cur.close()
                conn.close()
                st.success(f"Contacto guardado: {nom_limpio}")
                st.rerun()

    conn = get_conn()
    df_cli = pd.read_sql_query("SELECT id, nombre, telefono, desayuno, almuerzo, cena FROM clientes WHERE activo=TRUE", conn)
    conn.close()
    st.dataframe(df_cli, use_container_width=True, hide_index=True)
