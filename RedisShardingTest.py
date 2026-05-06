from redis.cluster import RedisCluster, ClusterNode

# Definimos los nodos explícitamente como objetos ClusterNode
nodes = [
    ClusterNode('redis-master1', 6379),
    ClusterNode('redis-master2', 6379),
    ClusterNode('redis-master3', 6379)
]
"""
Java/Jedis: Jedis is very persistent. 
When it starts, if it sees a node but the cluster isn't "Ready" 
(status: fail), it often retries the CLUSTER SLOTS command 
behind the scenes or waits a moment for the gossip protocol 
to stabilize across all 6 nodes.
Python (redis-py): The Python RedisCluster client is usually stricter.
 It connects, checks the state, and if the majority of slots aren't 
 assigned and "OK" at that exact microsecond, it throws the 
 ClusterUnavailableError (Cluster is down).
"""
try:
    rc = RedisCluster(startup_nodes=nodes, decode_responses=True, require_full_coverage=False)
    clave = "sensor:001"
    rc.set(clave, "25.5")
    print(f"Clave '{clave}' guardada correctamente.")

    # Obtenemos el nodo
    node = rc.get_node_from_key(clave)
    print(node);
    # Debug: Si vuelve a fallar, esto nos dirá qué es exactamente 'node'
    # print(f"DEBUG - Tipo de nodo: {type(node)} - Contenido: {node}")

    # Forma universal de extraer la info del nodo en redis-py moderno
    if node is None:
        location = "Desconocido (No se pudo determinar el nodo)"
    elif isinstance(node, dict):
        location = f"{node.get('host')}:{node.get('port')}"
    else:
        # Intentamos extraer host y port buscando en el objeto
        # La mayoría de las versiones modernas de redis-py usan .host y .port
        host = getattr(node, 'host', getattr(node, 'name', 'IP-Interna'))
        port = getattr(node, 'port', '6379')
        location = f"{host}:{port}"

    print(f"La clave reside en: {location}")

except Exception as e:
    # Esto atrapará el error y nos dirá la línea exacta si es necesario
    import traceback
    print(f"Error: {e}")
    # traceback.print_exc() # Descomenta esto para ver el error completo si persiste