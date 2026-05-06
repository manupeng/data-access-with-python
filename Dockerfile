# 1. Imagen base. Usamos una versión "slim" de Python 3 para que sea ligera.
# Basándonos en tu captura, usaremos la última versión estable de Python 3.
FROM python:3.12-slim

# 2. Establecer variables de entorno para evitar problemas de buffering y creación de archivos .pyc
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Crear y establecer el directorio de trabajo dentro del contenedor
WORKDIR /app

# 4. Instalar dependencias del sistema necesarias (si las hubiera).
# Para Redis y MySQL básicos, las versiones 'slim' suelen ser suficientes.
# Si usaras librerías que requieren compilación (como mysqlclient antigua),
# necesitarías: RUN apt-get update && apt-get install -y gcc default-libmysqlclient-dev

# 5. Copiar PRIMERO solo el archivo de requerimientos para aprovechar la caché de capas de Docker
COPY requirements.txt .

# 6. Instalar las dependencias de Python
RUN pip install --no-cache-dir -r requirements.txt

# 7. Copiar el resto del código fuente del proyecto al contenedor
# Nota: Usaremos un archivo .dockerignore para no copiar la carpeta .venv
COPY . .

# 8. Comando por defecto. Esto se ejecutará si no especificas nada al lanzar el contenedor.
# Por defecto, intentará ejecutar tu prueba de Sharding de Redis.
# Puedes cambiar esto por cualquiera de tus otros scripts (.py)


CMD ["python", "MongoShardingTest.py"]
# CMD ["python", "MongoReplicasetTest.py"]
# CMD ["python", "RedisShardingTest.py"]