import pandas as pd
import pywhatkit as kit
import time
import os
from datetime import datetime

# === Configuración de logs ===
os.makedirs("logs_mensajes", exist_ok=True)
fecha_actual = datetime.now().strftime("%Y-%m-%d")
ruta_log = f"logs_mensajes/{fecha_actual}_inasistencias.txt"

# === CONFIGURACIÓN ===
# Cambia este enlace por el real
ENLACE_GRABACIONES = "https://docs.google.com/spreadsheets/d/1ZP7VbyIqAId4VyNt7RL6kyUvx62swo6f/edit?gid=1037566499#gid=1037566499"


# === DÍAS FESTIVOS ===
# Marca TRUE si el día fue festivo (no se contará como falta)
# Marca FALSE si fue día normal de clase
LUNES_FESTIVO = True
MARTES_FESTIVO = False
MIERCOLES_FESTIVO = False
JUEVES_FESTIVO = False
VIERNES_FESTIVO = False

# === Cargar los datos desde el CSV ===
# Leer el CSV sin especificar dtype para manejar los decimales
df = pd.read_csv("bd.csv")

# Obtener los nombres de las columnas
columnas = df.columns.tolist()
# El teléfono está en la tercera columna (índice 2)
col_telefono = columnas[2]
col_nombre = columnas[0]

# Limpiar y preparar las columnas
# Convertir a string, quitar el .0 decimal y limpiar caracteres no numéricos
df["telefono_limpio"] = df[col_telefono].astype(str).str.replace('.0', '', regex=False).str.replace(r'\D', '', regex=True)
df["primer_nombre"] = df[col_nombre].astype(str).str.strip().str.split().str[0].str.capitalize()

# === Función para obtener los días que faltó ===
def obtener_dias_faltados(fila):
    """Retorna una lista con los días en que el estudiante faltó."""
    dias = []
    
    # Mapeo de días con su configuración de festivo
    dias_semana = {
        "Lunes": LUNES_FESTIVO,
        "Martes": MARTES_FESTIVO,
        "Miércoles": MIERCOLES_FESTIVO,
        "Jueves": JUEVES_FESTIVO,
        "Viernes": VIERNES_FESTIVO
    }
    
    for dia, es_festivo in dias_semana.items():
        # Solo contar la falta si el día NO es festivo
        if not es_festivo and dia in fila and str(fila[dia]).strip().upper() == "FALTÓ":
            dias.append(dia.lower())
    
    return dias

# === Función para formatear los días faltados ===
def formatear_dias(dias):
    """Convierte la lista de días en texto legible."""
    if len(dias) == 0:
        return ""
    elif len(dias) == 1:
        return dias[0]
    elif len(dias) == 2:
        return f"{dias[0]} y {dias[1]}"
    else:
        return ", ".join(dias[:-1]) + f" y {dias[-1]}"

# === Función para registrar logs ===
def registrar_log(mensaje_log: str):
    """Agrega una línea al archivo de log con timestamp."""
    with open(ruta_log, "a", encoding="utf-8") as log_file:
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_file.write(f"[{timestamp}] {mensaje_log}\n")

# === Filtrar solo estudiantes que faltaron más del 50% ===
df_filtrado = df[df["Falta_Más_50%"].str.strip().str.upper() == "SÍ"].copy()

# Mostrar información sobre días festivos
dias_festivos_activos = []
if LUNES_FESTIVO:
    dias_festivos_activos.append("Lunes")
if MARTES_FESTIVO:
    dias_festivos_activos.append("Martes")
if MIERCOLES_FESTIVO:
    dias_festivos_activos.append("Miércoles")
if JUEVES_FESTIVO:
    dias_festivos_activos.append("Jueves")
if VIERNES_FESTIVO:
    dias_festivos_activos.append("Viernes")

print("=" * 60)
if dias_festivos_activos:
    print(f"🎉 Días festivos configurados: {', '.join(dias_festivos_activos)}")
    print("   (Estos días NO se contarán como faltas)")
else:
    print("📅 No hay días festivos configurados esta semana")
print("=" * 60)

print(f"📊 Total de estudiantes en la base de datos: {len(df)}")
print(f"⚠️ Estudiantes con más del 50% de inasistencias: {len(df_filtrado)}")
print("-" * 60)

if len(df_filtrado) == 0:
    print("✅ ¡Excelente! No hay estudiantes con más del 50% de inasistencias.")
    registrar_log("✅ No hay estudiantes con más del 50% de inasistencias para contactar")
else:
    # === Envío de mensajes personalizados ===
    for idx, fila in df_filtrado.iterrows():
        numero = fila["telefono_limpio"]
        nombre = fila["primer_nombre"]
        
        # Agregar indicativo de Colombia si no lo tiene
        if not numero.startswith("57"):
            numero = "57" + numero
        
        # Obtener los días que faltó
        dias_faltados = obtener_dias_faltados(fila)
        dias_texto = formatear_dias(dias_faltados)
        
        mensaje = f"""Hola {nombre}, ¿cómo estás?

Noté que faltaste a más del 50% de las clases de la semana pasada y me gustaría saber: ¿Tienes algún inconveniente? ¿Pasó algo que no te gustó? ¿Podemos mejorar en algo?

Los días a los que faltaste fueron: {dias_texto}.

Quedo pendiente para ayudarte en lo que necesites. Adicionalmente, te comparto el enlace para las grabaciones y así te pongas al día:
{ENLACE_GRABACIONES}

Un saludo y espero vuelvas a las clases con nosotros."""

        try:
            kit.sendwhatmsg_instantly("+" + numero, mensaje)
            registrar_log(f"✅ Mensaje enviado a {nombre} (+{numero}) - Faltó: {dias_texto}")
            print(f"✅ Mensaje enviado a {nombre} (+{numero})")
            print(f"   Días faltados: {dias_texto}")
            time.sleep(15)
        except Exception as e:
            registrar_log(f"❌ Error al enviar mensaje a {nombre} (+{numero}): {e}")
            print(f"❌ Error al enviar mensaje a {nombre} (+{numero}): {e}")

print("\n" + "=" * 60)
print(f"📄 Registro guardado en: {ruta_log}")
print("=" * 60)