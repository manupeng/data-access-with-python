import time
from redis.sentinel import Sentinel

# 1. Configuración de los nodos Sentinel (IPs y puertos expuestos en Docker)
SENTINELS = [
    ('127.0.0.1', 26379),
    ('127.0.0.1', 26380),
    ('127.0.0.1', 26381)
]
MASTER_NAME = 'mymaster'  # Nombre configurado en sentinel.conf

def run_test():
    # 2. Inicializar Sentinel
    # socket_timeout ayuda a que no se bloquee si un nodo no responde
    sentinel = Sentinel(SENTINELS, socket_timeout=0.1)

    print(f"--- Conectando al clúster: {MASTER_NAME} ---")

    try:
        # 3. Obtener el cliente para el Maestro (para ESCRITURA)
        master = sentinel.master_for(MASTER_NAME, socket_timeout=0.1)
        
        # 4. Obtener el cliente para las Réplicas (para LECTURA)
        slave = sentinel.slave_for(MASTER_NAME, socket_timeout=0.1)

        # --- TEST DE ESCRITURA ---
        print("[Escritura] Guardando clave 'test_key' en el maestro...")
        master.set('test_key', 'Hola desde Python!')
        
        # Esperamos un momento para asegurar la replicación
        time.sleep(0.5)

        # --- TEST DE LECTURA ---
        print("[Lectura] Consultando 'test_key' desde una réplica...")
        value = slave.get('test_key')
        print(f"Resultado: {value.decode('utf-8')}")

        # --- IDENTIFICACIÓN ---
        master_host = sentinel.discover_master(MASTER_NAME)
        print(f"[Info] El maestro actual detectado por Sentinel es: {master_host}")

    except Exception as e:
        print(f"Error en la prueba: {e}")

if __name__ == "__main__":
    run_test()