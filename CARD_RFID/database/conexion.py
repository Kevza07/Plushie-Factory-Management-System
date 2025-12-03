# =============================================================== #
# Project: Plushie Factory Management System                      #
# RFID + DHT + Sales + Tickets + Statistics                       #
# Student: Kevin González Gutiérrez                               #
# Date: 02/12/25                                                  #
# =============================================================== #

import oracledb

# --- Configuración de la conexión ---
DB_USER = 'system'
DB_PASSWORD = 'system'
DB_DSN = 'localhost:1521/XE'

def obtener_conexion():
    """Devuelve una conexión activa a la base de datos Oracle."""
    try:
        conexion = oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DB_DSN)
        return conexion
    except oracledb.Error as e:
        print("Error al conectar con Oracle:", e)
        return None