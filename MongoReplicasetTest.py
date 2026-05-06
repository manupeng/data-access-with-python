from pymongo import MongoClient, errors

# Configuración de conexión al Replica Set
# Se pasan los puertos mapeados en el docker-compose
uri = "mongodb://mongo1:27018,mongo2:27019,mongo3:27020/?replicaSet=myReplicaSet"

try:
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    db = client.store_db
    products = db.products

    # 1. Limpieza inicial
    products.delete_many({})

    # 2. Inserción (Create)
    product_list = [
        {"name": "Laptop", "price": 1200.50, "category": "Electronics", "stock": 10},
        {"name": "Mouse", "price": 25.00, "category": "Electronics", "stock": 50},
        {"name": "Teclado", "price": 45.00, "category": "Electronics", "stock": 30},
        {"name": "Monitor", "price": 300.00, "category": "Electronics", "stock": 15}
    ]
    products.insert_many(product_list)
    print("Documentos insertados con éxito.")

    # 3. Consultas Variadas (Read)
    print("\n--- Productos con precio > 100 ---")
    for p in products.find({"price": {"$gt": 100}}):
        print(f"- {p['name']}: ${p['price']}")

    # 4. Actualización (Update)
    products.update_one({"name": "Laptop"}, {"$inc": {"stock": -1}})
    print("\nStock de Laptop actualizado.")

    # 5. Agregación (Suma de stock por categoría)
    print("\n--- Stock total por categoría ---")
    pipeline = [
        {"$group": {"_id": "$category", "totalStock": {"$sum": "$stock"}}}
    ]
    for result in products.aggregate(pipeline):
        print(f"Categoría: {result['_id']}, Total: {result['totalStock']}")

except errors.ConnectionFailure as e:
    print(f"Error de conexión: {e}")
finally:
    client.close()
