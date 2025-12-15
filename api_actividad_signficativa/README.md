# 🛒 E-commerce API con FastAPI y MongoDB

API REST completa para una aplicación de e-commerce, diseñada para integrarse perfectamente con aplicaciones Flutter usando el patrón MVVM.

## 🚀 Características

- 🛍️ **Gestión de Productos**: CRUD completo con búsqueda y filtros
- 📁 **Categorías**: Organización de productos
- 🛒 **Carrito de Compras**: Gestión de items y cantidades
- 📦 **Órdenes**: Creación y seguimiento de pedidos
- 📊 **Documentación Automática**: Swagger UI y ReDoc
- 🔓 **API Pública**: Sin necesidad de autenticación

## 📋 Requisitos Previos

- Python 3.8 o superior
- MongoDB 4.4 o superior
- pip (gestor de paquetes de Python)

## 🔧 Instalación

### 1. Clonar o descargar el proyecto

```bash
cd api_actividad_signficativa
```

### 2. Crear entorno virtual

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo `.env.example` a `.env` y configura tus variables:

```powershell
Copy-Item .env.example .env
```

Edita el archivo `.env`:

```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=ecommerce_db
```

### 5. Iniciar MongoDB

Asegúrate de que MongoDB esté corriendo en tu sistema:

```powershell
# Si tienes MongoDB instalado localmente
mongod
```

O usa MongoDB Atlas (cloud) y actualiza la URL en `.env`.

### 6. Ejecutar la API

```powershell
uvicorn main:app --reload
```

La API estará disponible en: `http://localhost:8000`

## 📚 Documentación de la API

Una vez que la API esté corriendo, puedes acceder a:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 Endpoints Principales

### Productos

- `GET /api/products` - Listar productos (con filtros)
- `GET /api/products/{id}` - Obtener producto por ID
- `POST /api/products` - Crear producto
- `PUT /api/products/{id}` - Actualizar producto
- `DELETE /api/products/{id}` - Eliminar producto

### Categorías

- `GET /api/categories` - Listar categorías
- `GET /api/categories/{id}` - Obtener categoría por ID
- `POST /api/categories` - Crear categoría
- `PUT /api/categories/{id}` - Actualizar categoría
- `DELETE /api/categories/{id}` - Eliminar categoría

### Carrito

- `GET /api/cart/{user_id}` - Obtener carrito del usuario
- `POST /api/cart/{user_id}/items` - Agregar producto al carrito
- `PUT /api/cart/{user_id}/items/{product_id}` - Actualizar cantidad
- `DELETE /api/cart/{user_id}/items/{product_id}` - Eliminar del carrito
- `DELETE /api/cart/{user_id}` - Vaciar carrito

### Órdenes

- `GET /api/orders/{user_id}` - Listar órdenes del usuario
- `GET /api/orders/{user_id}/order/{order_id}` - Obtener orden por ID
- `POST /api/orders/{user_id}` - Crear orden desde carrito
- `PATCH /api/orders/{user_id}/order/{order_id}` - Actualizar estado de orden

## 🧪 Ejemplos de Uso

### Crear una categoría

```bash
curl -X POST "http://localhost:8000/api/categories" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Electrónica",
    "description": "Productos electrónicos"
  }'
```

### Crear un producto

```bash
curl -X POST "http://localhost:8000/api/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop HP",
    "description": "Laptop de alta gama",
    "price": 1200.00,
    "stock": 10,
    "category_id": "id_de_categoria_aqui"
  }'
```

### Buscar productos

```bash
curl "http://localhost:8000/api/products?search=laptop&min_price=500&max_price=2000"
```

## 📱 Integración con Flutter (MVVM)

### Estructura recomendada en Flutter:

```
lib/
├── models/           # Modelos de datos (Product, Category, etc.)
├── viewmodels/       # ViewModels (lógica de negocio)
├── views/            # Vistas (UI)
├── services/         # Servicios de API
└── repositories/     # Repositorios (capa de datos)
```

### Ejemplo de servicio en Flutter:

```dart
class ApiService {
  final String baseUrl = 'http://localhost:8000/api';

  Future<List<Product>> getProducts() async {
    final response = await http.get(
      Uri.parse('$baseUrl/products'),
      headers: {'Content-Type': 'application/json'},
    );
    
    if (response.statusCode == 200) {
      final List data = jsonDecode(response.body);
      return data.map((json) => Product.fromJson(json)).toList();
    }
    throw Exception('Error al cargar productos');
  }

  Future<void> addToCart(String userId, String productId, int quantity) async {
    final response = await http.post(
      Uri.parse('$baseUrl/cart/$userId/items'),
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({
        'product_id': productId,
        'quantity': quantity,
      }),
    );
    
    if (response.statusCode != 200) {
      throw Exception('Error al agregar al carrito');
    }
  }
}
```

## 🗃️ Estructura del Proyecto

```
api_actividad_signficativa/
├── config/
│   ├── __init__.py
│   └── database.py          # Configuración de MongoDB
├── models/
│   ├── __init__.py
│   └── schemas.py           # Modelos Pydantic
├── routes/
│   ├── __init__.py
│   ├── products.py          # Endpoints de productos
│   ├── categories.py        # Endpoints de categorías
│   ├── cart.py              # Endpoints de carrito
│   └── orders.py            # Endpoints de órdenes
├── main.py                  # Punto de entrada de la aplicación
├── requirements.txt         # Dependencias
├── .env.example            # Ejemplo de variables de entorno
├── .gitignore
└── README.md
```

## 🔒 Estados de Órdenes

- `pending` - Orden creada, esperando confirmación
- `confirmed` - Orden confirmada
- `shipped` - Orden enviada
- `delivered` - Orden entregada
- `cancelled` - Orden cancelada

## 📝 Notas Importantes

- La API es completamente pública (no requiere autenticación)
- Los endpoints de carrito y órdenes requieren pasar el `user_id` como parámetro
- La eliminación de productos es "soft delete" (marca como inactivo)
- No se pueden eliminar categorías con productos asociados
- El stock se reduce automáticamente al crear una orden
- Al cancelar una orden en estado "pending", el stock se restaura

## 🚀 Despliegue en Producción

Para producción, considera:

1. Usar un servidor ASGI como Gunicorn + Uvicorn
2. Configurar HTTPS
3. Actualizar `allow_origins` en CORS para solo permitir tu dominio
4. Usar MongoDB Atlas o un servidor MongoDB dedicado
5. Implementar rate limiting
6. Configurar logging apropiado
7. Agregar validación de user_id según tu sistema de autenticación

## 🤝 Contribuir

Si encuentras algún bug o tienes sugerencias, siéntete libre de crear un issue o pull request.

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

---

**¡Feliz desarrollo! 🎉**
