import mysql.connector
import time
import random

# Esto te mostrará cómo usar el método connect
# help(mysql.connector.connect)

# Configuración de los nodos
CONFIG_MASTER = {
    'host': 'localhost',
    'port': 3310,
    'user': 'root',
    'password': 'root',
    'database': 'testdb'
}

CONFIG_REPLICAS = [
    {'host': 'localhost', 'port': 3308, 'user': 'root', 'password': 'root', 'database': 'testdb'},
    {'host': 'localhost', 'port': 3309, 'user': 'root', 'password': 'root', 'database': 'testdb'}
]

def run_test():
    try:
        # --- 1. FASE DE ESCRITURA (MAESTRO) ---
        print("--- 1. CONECTANDO AL MAESTRO (Puerto 3310) ---")
        
        # 'with' funciona como el Try-with-resources de Java. 
        # Al terminar el bloque, master_conn.close() se llama automáticamente.
        # El doble asterisco ** se usa para Desempaquetado de Diccionarios.
        with mysql.connector.connect(**CONFIG_MASTER) as master_conn:
            # También abrimos el cursor con 'with' para asegurar su cierre.
            with master_conn.cursor() as cursor:
                # Crear tabla e insertar datos
                cursor.execute("DROP TABLE IF EXISTS users_py")
                cursor.execute("CREATE TABLE users_py (id INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(50), email VARCHAR(100))")
                
                # Define una Lista de Tuplas, ('python_dev', 'guido@python.org') es una tupla
                users_to_insert = [
                    ('python_dev', 'guido@python.org'),
                    ('data_wiz', 'stats@scipy.org'),
                    ('django_fan', 'web@framework.com')
                ]
                
                sql = "INSERT INTO users_py (username, email) VALUES (%s, %s)"
                # executemany realiza una inserción masiva eficiente
                cursor.executemany(sql, users_to_insert)
                
                master_conn.commit()
                print(f"Escritura exitosa: {cursor.rowcount} usuarios insertados.")
            
            # Al salir del nivel de indentación anterior, el cursor ya se cerró.
        # Al salir de este nivel, la conexión master_conn ya se cerró.

        print("\nEsperando 2 segundos para que la replicación sincronice...")
        time.sleep(2)

        # --- 2. FASE DE LECTURA (RÉPLICAS CON BALANCEO MANUAL) ---
        print("--- 2. LECTURA BALANCEADA DESDE RÉPLICAS ---")
        
        for i in range(6):
            # Elegimos una réplica al azar para simular balanceo
            replica_config = random.choice(CONFIG_REPLICAS)
            
            # Usar 'with' dentro de un bucle es muy útil para no dejar conexiones abiertas.
            with mysql.connector.connect(**replica_config) as replica_conn:
                # dictionary=True permite acceder a las columnas por nombre (row['username'])
                with replica_conn.cursor(dictionary=True) as replica_cursor:
                    
                    # Consultamos el dato y el @@server_id para verificar de qué nodo viene la info
                    replica_cursor.execute("SELECT username, email, @@server_id FROM users_py ORDER BY RAND() LIMIT 1")
                    row = replica_cursor.fetchone()
                    
                    if row:
                        print(f"Lectura {i+1} | Server ID [{row['@@server_id']}] | Puerto: {replica_config['port']} -> Usuario: {row['username']}")
            
            # Los recursos de la réplica se cierran aquí automáticamente en cada iteración del bucle.
            time.sleep(0.5)

    except mysql.connector.Error as err:
        # Si ocurre un error dentro de cualquier bloque 'with', 
        # Python cierra la conexión antes de saltar a este bloque 'except'.
        print(f"Error: {err}")

if __name__ == "__main__":
    run_test()