# =============================================================== #
# Project: Plushie Factory Management System.                     #
# RFID + DHT11.                                                   #
# Student: Kevin González Gutiérrez.                              #
# Date: 02/12/25.                                                 #
# =============================================================== #

Este proyecto implementa una plataforma web de gestión industrial integral para la fábrica de peluches "Los Peluches".
El sistema integra tecnología IoT (RFID y DHT11) con un backend robusto basado en Flask y la base de datos Oracle 
para optimizar el control de asistencia, monitoreo ambiental, ventas, y producción.

# Tecnología y arquitectura.

| Componente | Descripción | Herramienta |
| Backend |  Lógica de la aplicación y API REST para la integración IoT. | Python 3.11.9, Flask |
| Base de datos | Almacenamiento transaccional y persistente de todos los datos (usuarios, inventario, ventas, alertas, monitoreo). | Oracle Database (oracledb) |
| Integración IoT (OT) | Captura de datos físicos de asistencia y condiciones ambientales. | ESP32 (Arduino IDE), RFID (MFRC522), DHT11 |
| Generación de reportes | Creación de documentos de auditoría y reportes detallados. | CSV, ReportLab (para tickets PDF) |
| Visualización de datos | Presentación de métricas de rendimiento (KPIs) en tiempo real. | HTML5, CSS3, JavaScript, Chart.js |

# Características clave.

1.- Control Operacional y asistencia (RFID).
* Seguridad y roles: Autenticación de usuarios por roles definidos (owner y employee).
* Asistencia en tiempo real: Sistema de registro de entrada/salida (check-in/check-out) mediante escaneo de etiquetas RFID.
* Retroalimentación inmediata: El hardware IoT (ESP32) recibe confirmación de la transacción (éxito/fallo) y lo muestra a través de LEDs.
* Alerta de seguridad: Generación de alertas críticas ante escaneos de tarjetas RFID no autorizadas.

2.- Monitoreo ambiental (DHT11).
* Adquisición de datos: El sensor DHT11 transmite continuamente la temperatura y humedad del almacén al sistema central.
* Alertas proactivas: El backend Flask comprueba los umbrales de seguridad (ej., temperatura alta) y genera automáticamente alertas críticas en el dashboard del propietario.
* Gestión de alertas: El owner puede revisar las alertas activas y marcarlas como resueltas.

3.- Gestión de negocio (BI y ERP).
* Punto de venta (POS): Módulo de ventas con validación de stock en vivo y manejo de carrito de compra/impuestos.
* Trazabilidad de producción: Registro de lotes de productos terminados, actualizando el stock de venta.
* Inteligencia de negocio: Panel de Estadísticas con gráficos dinámicos (Chart.js) sobre ingresos, volumen de ventas y estado de stock de materiales.
* Reportes de auditoría: Exportación de informes detallados en CSV:

* Reporte de asistencia mensual (horas trabajadas por RFID).
* Reporte de inventario crítico (materiales/productos por debajo del stock mínimo).
* Documentación legal: Generación de tickets de venta en formato PDF (ReportLab) desde el historial de transacciones.

# Requisitos del sistema.

* Software de desarrollo: Python 3.11.9 y el entorno Arduino IDE para el ESP32.
* Base de datos: Oracle Database (XE o superior).
* Componentes físicos: Módulo ESP32, lector RFID (MFRC522), sensor DHT11, LEDs RGB.

# Configuración e instalación.

1.- Dependencias Python: Instale los módulos de Python listados en requerimientos.txt (incluyendo Flask, oracledb, reportlab, etc.).
2.- Base de datos (Estructura): Ejecute el script SQL database.sql en su servidor Oracle para crear todas las tablas (users, products, attendance, sales, monitoring, etc.).
3.- Configuración del Servidor: Ejecute la aplicación principal. Debe ejecutarse con host='0.0.0.0' para ser accesible desde el ESP32: python app.py.
4.- Configuración IoT (ESP32): Edite el script de Arduino para actualizar:
* Las credenciales de WiFi (ssid y password).
* La dirección IP del servidor (reemplace http://192.168.100.5:5000/... con la IP local de la PC que ejecuta app.py).

# Credenciales de prueba.

| Rol | Usuario (Username o Email) | Contraseña |  RFID UID asignado |
| Owner (dueño) | Kevza o gabriel.gutierritos12@gmail.com | @Kevzakevinas7 | 2A:BF:A7:44 |
| Employee (empleado) | Celso07 o celso.gonzalezdiaz@gmail.com | celso123 | 83:CF:7A:28 |