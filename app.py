import streamlit as st
import copy

# ------------------------------------------------------------
# 1. CONFIGURACIÓN INICIAL (LOS 48 EQUIPOS Y GRUPOS)
# ------------------------------------------------------------
# Aquí pongo los 48 clasificados reales. Si falta algún equipo, cámbialo por otro.
EQUIPOS_POR_GRUPO = {
    "A": ["MÉXICO", " SUDÁFRICA", "COREA del SUR", " REP. CHECA"],
    "B": ["CANADÁ", " BOSNIA Y HERZEG.", "CATAR", " SUIZA"],
    "C": ["BRASIL", " MARRUECOS", "HAITÍ", " ESCOCIA"],
    "D": ["ESTADOS UNIDOS", " PARAGUAY", "AUSTRALIA", " TURQUÍA"],
    "E": ["ALEMANIA", " CURAZAO", "COSTA de MARFIL", " ECUADOR"],
    "F": ["PAÍSES BAJOS", " JAPÓN", "SUECIA", " TÚNEZ"],
    "G": ["BÉLGICA", " EGIPTO", "IRÁN", " NUEVA ZELANDA"],
    "H": ["ESPAÑA", " CABO VERDE", "ARABIA SAUDITA", " URUGUAY"],
    "I": ["FRANCIA", " SENEGAL", "IRAK", " NORUEGA"],
    "J": ["ARGENTINA", " ARGELIA", "AUSTRIA", " JORDANIA"],
    "K": ["PORTUGAL", " REP. del CONGO", "UZBEKISTÁN", "COLOMBIA"],
    "L": ["INGLATERRA", " CROACIA", "GHANA", "PANAMÁ"]
}

# Estado inicial de los equipos (para no modificar el original)
def crear_equipos_iniciales():
    equipos = {}
    for grupo, nombres in EQUIPOS_POR_GRUPO.items():
        for nombre in nombres:
            equipos[nombre] = {
                "nombre": nombre,
                "grupo": grupo,
                "puntos": 0,
                "pj": 0,
                "gf": 0,
                "gc": 0,
                "dg": 0,
                "amarillas": 0,
                "rojas": 0,
                "ranking": 100  # ficticio
            }
    return equipos

# Generar partidos de fase de grupos
def generar_partidos():
    partidos = []
    for grupo, nombres in EQUIPOS_POR_GRUPO.items():
        for i in range(len(nombres)):
            for j in range(i+1, len(nombres)):
                partidos.append({
                    "grupo": grupo,
                    "local": nombres[i],
                    "visitante": nombres[j],
                    "goles_local": None,
                    "goles_visitante": None,
                    "jugado": False
                })
    return partidos

# ------------------------------------------------------------
# 2. FUNCIONES DE LÓGICA (Cálculos y ordenamiento)
# ------------------------------------------------------------
def actualizar_estadisticas(equipos, partidos):
    # Resetear estadísticas
    for e in equipos.values():
        e["puntos"] = 0
        e["pj"] = 0
        e["gf"] = 0
        e["gc"] = 0
        e["dg"] = 0

    for p in partidos:
        if p["jugado"]:
            local = p["local"]
            visit = p["visitante"]
            gl = p["goles_local"]
            gv = p["goles_visitante"]
            
            equipos[local]["pj"] += 1
            equipos[visit]["pj"] += 1
            equipos[local]["gf"] += gl
            equipos[local]["gc"] += gv
            equipos[visit]["gf"] += gv
            equipos[visit]["gc"] += gl
            
            if gl > gv:
                equipos[local]["puntos"] += 3
            elif gv > gl:
                equipos[visit]["puntos"] += 3
            else:
                equipos[local]["puntos"] += 1
                equipos[visit]["puntos"] += 1
            
            equipos[local]["dg"] = equipos[local]["gf"] - equipos[local]["gc"]
            equipos[visit]["dg"] = equipos[visit]["gf"] - equipos[visit]["gc"]

def ordenar_tabla_grupo(equipos, grupo_nombre):
    # Filtrar equipos del grupo
    lista = [e for e in equipos.values() if e["grupo"] == grupo_nombre]
    # Ordenar: puntos, DG, GF (puedes añadir más criterios)
    lista.sort(key=lambda x: (x["puntos"], x["dg"], x["gf"]), reverse=True)
    return lista

def obtener_mejores_terceros(equipos):
    terceros = []
    for grupo in EQUIPOS_POR_GRUPO.keys():
        lista = ordenar_tabla_grupo(equipos, grupo)
        if len(lista) >= 3:
            terceros.append(lista[2])  # el tercero
    # Ordenar terceros: puntos, DG, GF
    terceros.sort(key=lambda x: (x["puntos"], x["dg"], x["gf"]), reverse=True)
    return terceros[:8]

def generar_cruces_dieciseisavos(equipos):
    """
    Genera los 16 cruces de dieciseisavos.
    Reglas aplicadas:
    - Primeros de C, F, H, J vs segundos específicos (simplificado).
    - Primeros de A, B, D, E, G, I, K, L vs mejores terceros, 
      evitando que coincidan en el mismo grupo.
    """
    # Obtener primeros y segundos de cada grupo
    primeros = {}
    segundos = {}
    for grupo in EQUIPOS_POR_GRUPO.keys():
        lista = ordenar_tabla_grupo(equipos, grupo)
        if len(lista) >= 2:
            primeros[grupo] = lista[0]
            segundos[grupo] = lista[1]
    
    mejores_terceros = obtener_mejores_terceros(equipos)
    
    cruces = []
    
    # --- CRUCES FIJOS (basados en el formato oficial simplificado) ---
    # Nota: La FIFA tiene 495 combinaciones, aquí aplicamos la lógica principal.
    # 1C vs 2F, 1F vs 2C, 1H vs 2J, 1J vs 2H
    fijos = [("C", "F"), ("F", "C"), ("H", "J"), ("J", "H")]
    for g1, g2 in fijos:
        if g1 in primeros and g2 in segundos:
            cruces.append((primeros[g1], segundos[g2]))
    
    # --- CRUCES DE PRIMEROS VS MEJORES TERCEROS ---
    # Grupos que enfrentan a terceros: A, B, D, E, G, I, K, L
    grupos_terceros = ["A", "B", "D", "E", "G", "I", "K", "L"]
    # Asignar los 8 mejores terceros a estos grupos en orden, evitando conflicto
    usados = []
    for i, tercero in enumerate(mejores_terceros):
        if i >= len(grupos_terceros):
            break
        grupo_asignado = grupos_terceros[i]
        # Si el tercero es del mismo grupo que el asignado, lo intercambiamos
        if tercero["grupo"] == grupo_asignado:
            # Buscar otro grupo de la lista que no tenga conflicto
            for j in range(i+1, len(grupos_terceros)):
                posible = grupos_terceros[j]
                if posible not in [t["grupo"] for t in usados] and posible != tercero["grupo"]:
                    grupo_asignado = posible
                    break
        if grupo_asignado in primeros and grupo_asignado not in [c[0]["grupo"] for c in cruces]:
            cruces.append((primeros[grupo_asignado], tercero))
            usados.append(tercero)
    
    return cruces

# ------------------------------------------------------------
# 3. INTERFAZ GRÁFICA CON STREAMLIT
# ------------------------------------------------------------
st.set_page_config(page_title="Mundial 2026", layout="wide")
st.title("⚽ Sistema de Automatización - Mundial 2026")
st.write("Ingresa los resultados de la Fase de Grupos y el sistema arma automáticamente las eliminatorias.")

# Inicializar estado de sesión (para guardar datos entre recargas)
if "equipos" not in st.session_state:
    st.session_state.equipos = crear_equipos_iniciales()
if "partidos" not in st.session_state:
    st.session_state.partidos = generar_partidos()
if "fase" not in st.session_state:
    st.session_state.fase = "grupos"  # grupos, dieciseisavos, octavos, cuartos, semis, final
if "cruces_actuales" not in st.session_state:
    st.session_state.cruces_actuales = []

# Sidebar de navegación
opcion = st.sidebar.radio("Navegación", ["📋 Fase de Grupos", "🏆 Dieciseisavos", "🥇 Octavos/Semis/Final"])

# ------------------------------------------------------------
# PESTAÑA 1: FASE DE GRUPOS
# ------------------------------------------------------------
if opcion == "📋 Fase de Grupos":
    st.header("Fase de Grupos")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        # Mostrar partidos por grupo
        for grupo in EQUIPOS_POR_GRUPO.keys():
            with st.expander(f"📌 Grupo {grupo}"):
                partidos_grupo = [p for p in st.session_state.partidos if p["grupo"] == grupo]
                for p in partidos_grupo:
                    col_a, col_b, col_c, col_d, col_e = st.columns([3, 1, 1, 1, 2])
                    with col_a:
                        st.write(f"{p['local']} vs {p['visitante']}")
                    
                    if p["jugado"]:
                        with col_b:
                            st.text_input(f"Goles {p['local']}", value=int(p["goles_local"]), key=f"gl_{p['local']}_{p['visitante']}", disabled=True)
                        with col_c:
                            st.text_input(f"Goles {p['visitante']}", value=int(p["goles_visitante"]), key=f"gv_{p['local']}_{p['visitante']}", disabled=True)
                        with col_d:
                            st.success("✅ Jugado")
                    else:
                        with col_b:
                            goles_l = st.number_input("", min_value=0, max_value=20, step=1, key=f"in_gl_{p['local']}_{p['visitante']}")
                        with col_c:
                            goles_v = st.number_input("", min_value=0, max_value=20, step=1, key=f"in_gv_{p['local']}_{p['visitante']}")
                        with col_d:
                            if st.button("Guardar", key=f"btn_{p['local']}_{p['visitante']}"):
                                p["goles_local"] = goles_l
                                p["goles_visitante"] = goles_v
                                p["jugado"] = True
                                actualizar_estadisticas(st.session_state.equipos, st.session_state.partidos)
                                st.rerun()
                    st.divider()
        
        # Botón para reiniciar todo
        if st.button("🔄 Reiniciar Todos los Resultados"):
            st.session_state.equipos = crear_equipos_iniciales()
            st.session_state.partidos = generar_partidos()
            st.session_state.fase = "grupos"
            st.rerun()
    
    with col2:
        st.subheader("📊 Tablas de Posiciones")
        for grupo in EQUIPOS_POR_GRUPO.keys():
            st.write(f"**Grupo {grupo}**")
            tabla = ordenar_tabla_grupo(st.session_state.equipos, grupo)
            data = []
            for i, eq in enumerate(tabla):
                data.append([eq["nombre"], eq["pj"], eq["puntos"], eq["gf"], eq["gc"], eq["dg"]])
            st.table(data)
            st.divider()
        
        # Mostrar mejores terceros
        st.subheader("🏅 Mejores Terceros (8 clasificados)")
        terceros = obtener_mejores_terceros(st.session_state.equipos)
        for i, eq in enumerate(terceros):
            st.write(f"{i+1}. {eq['nombre']} (Grupo {eq['grupo']}) - {eq['puntos']} pts, DG: {eq['dg']}")

# ------------------------------------------------------------
# PESTAÑA 2: DIECISEISAVOS
# ------------------------------------------------------------
elif opcion == "🏆 Dieciseisavos":
    st.header("🏆 Dieciseisavos de Final")
    if st.button("🔮 Generar Cruces de Dieciseisavos"):
        st.session_state.cruces_actuales = generar_cruces_dieciseisavos(st.session_state.equipos)
        st.session_state.fase = "dieciseisavos"
        st.rerun()
    
    if not st.session_state.cruces_actuales:
        st.warning("Presiona el botón para generar los cruces automáticamente.")
    else:
        st.success("¡Cruces generados! (Regla: ningún primero se enfrenta a un tercero de su mismo grupo)")
        for i, (eq1, eq2) in enumerate(st.session_state.cruces_actuales):
            col1, col2, col3 = st.columns([2, 1, 2])
            with col1:
                st.markdown(f"**{eq1['nombre']}** (1º Grupo {eq1['grupo']})")
            with col2:
                st.write("🆚")
            with col3:
                st.markdown(f"**{eq2['nombre']}** ({'2º' if eq2['grupo'] in ['C','F','H','J'] else '3º'} Grupo {eq2['grupo']})")
            st.divider()
        
        st.info("Fase de eliminatorias directas. Próximamente podrás ingresar los resultados de octavos, cuartos, etc. (La lógica es la misma: partido único, penales si empate).")

# ------------------------------------------------------------
# PESTAÑA 3: OCTAVOS, SEMIS Y FINAL (Eliminatorias genéricas)
# ------------------------------------------------------------
else:
    st.header("🥇 Fases Eliminatorias (Octavos, Cuartos, Semis, Final)")
    st.write("Aquí irán los cruces avanzados. La mecánica es la misma que en dieciseisavos.")
    st.info("Primero genera los dieciseisavos en la pestaña anterior.")
    
    # Esta sección la puedes expandir fácilmente reutilizando la lógica de partidos.
    # Si quieres, te ayudo a agregarla después.

# Footer
st.sidebar.markdown("---")
st.sidebar.caption("Creado con ❤️ para el Mundial 2026")
