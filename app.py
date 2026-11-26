SCHEMA_PATH = "schema.sql"


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    if os.path.exists(SCHEMA_PATH):
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            sql_script = f.read()
        cur.executescript(sql_script)
        conn.commit()
    else:
        st.error(f"No se encontró el archivo {SCHEMA_PATH} en el repositorio.")

    conn.close()
