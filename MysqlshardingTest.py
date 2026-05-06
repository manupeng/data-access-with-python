import mysql.connector
"""
Estrategía de administración de la clave de partición: 
la aplicación o un Proxy debe decidir.
Partitioning (Nativo)> Un solo servidor, varios archivos de disco.
Sharding (Arquitectural)> Múltiples servidores independientes.
"""


# Datos de los nodos, un diccionario anidado
shards = {
    "mysql_shard_1": {"port": 3301, "range": range(1, 101)},
    "mysql_shard_2": {"port": 3302, "range": range(101, 201)},
    "mysql_shard_3": {"port": 3303, "range": range(201, 1000)}
}

def get_shard_config(user_id):
    for name, config in shards.items():
        print(f"the shard name is : {name}")
        print(f"the shard config is : {config}")
        # config["range"] acceder el campo "range" del diccionario
        if user_id in config["range"]:
            return config
    return None

def insert_user(user_id, name, email):
    config = get_shard_config(user_id)
    if not config:
        print(f"Error: ID {user_id} fuera de rango.")
        return

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="root_password",
        database="app_db",
        port=config["port"]
    )
    cursor = conn.cursor()
    query = "INSERT INTO users (id, name, email) VALUES (%s, %s, %s)"
    cursor.execute(query, (user_id, name, email))
    conn.commit()
    print(f"Usuario {name} insertado exitosamente en el {config['port']}")
    conn.close()

# --- DATOS DE TEST ---
test_data = [
    (10, "Alice", "alice@example.com"),   # Debería ir al Shard 1
    (150, "Bob", "bob@example.com"),      # Debería ir al Shard 2
    (250, "Charlie", "charlie@db.com")    # Debería ir al Shard 3
]

for uid, name, mail in test_data:
    insert_user(uid, name, mail)