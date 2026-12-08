import json
from datetime import datetime, timedelta
from pathlib import Path

ARCHIVO_DB = Path("registros_pickers.json")
PUNTAJE_APROBACION = 18
MAX_INTENTOS = 3
HORAS_ESPERA = 24
DIAS_BLOQUEO_TEMPORAL = 15

def cargar_datos():
    if ARCHIVO_DB.exists():
        return json.loads(ARCHIVO_DB.read_text(encoding="utf-8"))
    return {}

def guardar_datos(datos):
    ARCHIVO_DB.write_text(json.dumps(datos, indent=2, default=str), encoding="utf-8")

def verificar_acceso(correo):
    datos = cargar_datos()
    correo = correo.strip().lower()
    ahora = datetime.now()

    if correo not in datos:
        return True, "Habilitado para Intento 1."

    usuario = datos[correo]
    if usuario["aprobado"]:
        return False, "Ya aprobaste la certificación. Avanza a agendar tu cupo presencial."

    ultimo_intento = datetime.fromisoformat(usuario["ultimo_intento"])
    intentos = usuario["intentos"]

    if intentos >= MAX_INTENTOS:
        fin_bloqueo = ultimo_intento + timedelta(days=DIAS_BLOQUEO_TEMPORAL)
        if ahora < fin_bloqueo:
            dias_restantes = (fin_bloqueo - ahora).days + 1
            return False, f"Bloqueo temporal activo tras 3 intentos fallidos. Podrás volver a postular en {dias_restantes} día(s)."
        else:
            datos[correo] = {"intentos": 0, "aprobado": False, "ultimo_intento": None}
            guardar_datos(datos)
            return True, "Bloqueo temporal finalizado. Habilitado para nuevo ciclo (Intento 1)."

    proxima_fecha = ultimo_intento + timedelta(hours=HORAS_ESPERA)
    if ahora < proxima_fecha:
        horas_restantes = round((proxima_fecha - ahora).total_seconds() / 3600, 1)
        return False, f"Debes esperar 24 horas para repasar los videos. Te faltan {horas_restantes} horas."

    return True, f"Habilitado para Intento {intentos + 1} de {MAX_INTENTOS}."

def registrar_resultado(correo, puntaje):
    puede_rendir, mensaje = verificar_acceso(correo)
    if not puede_rendir:
        return mensaje

    datos = cargar_datos()
    correo = correo.strip().lower()
    ahora = datetime.now().isoformat()

    intentos_previos = datos.get(correo, {}).get("intentos", 0)
    nuevo_intento = intentos_previos + 1
    aprobado = puntaje >= PUNTAJE_APROBACION

    datos[correo] = {
        "intentos": nuevo_intento,
        "aprobado": aprobado,
        "ultimo_intento": ahora,
        "ultimo_puntaje": puntaje
    }
    guardar_datos(datos)

    if aprobado:
        return f"¡APROBADO ({puntaje}/20)! Habilitado para agendar inducción presencial."
    elif nuevo_intento < MAX_INTENTOS:
        return f"REPROBADO ({puntaje}/20). Intento {nuevo_intento}/{MAX_INTENTOS}. Espera 24 horas para volver a intentarlo."
    else:
        return f"REPROBADO ({puntaje}/20). Agotaste tus {MAX_INTENTOS} intentos. Tu postulación entra en pausa temporal por {DIAS_BLOQUEO_TEMPORAL} días."

print("--- PRUEBA 1 (Reprueba) ---")
print(registrar_resultado("picker.prueba@gmail.com", 14))

print("\n--- PRUEBA 2 (Intenta entrar de inmediato sin esperar 24 hrs) ---")
print(verificar_acceso("picker.prueba@gmail.com"))

import json
from datetime import datetime, timedelta

datos_simulados = {
    "picker.fallo3@gmail.com": {
        "intentos": 3,
        "aprobado": False,
        "ultimo_intento": (datetime.now() - timedelta(days=2)).isoformat(),
        "ultimo_puntaje": 12
    }
}
guardar_datos(datos_simulados)

print(verificar_acceso("picker.fallo3@gmail.com"))
