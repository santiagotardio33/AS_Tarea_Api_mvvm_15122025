# E-Commerce Flutter App con MVVM

Aplicación Flutter de e-commerce que consume una API REST desarrollada con FastAPI y MongoDB.

## Características

✅ **Arquitectura MVVM** (Model-View-ViewModel)
✅ **Gestión de estado** con Provider
✅ **Productos** - Listado, búsqueda y filtros por categoría
✅ **Carrito de compras** - Agregar, actualizar y eliminar productos
✅ **Órdenes** - Crear y visualizar historial de pedidos
✅ **UI/UX moderna** con Material Design 3

## Estructura del Proyecto

```
lib/
├── models/           # Modelos de datos
│   ├── product_model.dart
│   ├── category_model.dart
│   ├── cart_model.dart
│   └── order_model.dart
├── services/         # Servicios de API
│   ├── api_service.dart
│   ├── product_service.dart
│   ├── category_service.dart
│   ├── cart_service.dart
│   └── order_service.dart
├── viewmodels/       # ViewModels (Lógica de negocio)
│   ├── product_viewmodel.dart
│   ├── cart_viewmodel.dart
│   └── order_viewmodel.dart
├── views/            # Vistas de la aplicación
│   ├── product_list_view.dart
│   ├── product_detail_view.dart
│   ├── cart_view.dart
│   ├── checkout_view.dart
│   ├── order_confirmation_view.dart
│   ├── orders_view.dart
│   └── order_detail_view.dart
├── utils/            # Utilidades y constantes
│   └── constants.dart
└── main.dart         # Punto de entrada
```

## Configuración

### 1. Configurar la API

Primero, debes iniciar tu API de FastAPI:

```bash
cd api_actividad_signficativa
pip install -r requirements.txt
uvicorn main:app --reload
```

La API estará disponible en `http://localhost:8000`

### 2. Configurar la URL de la API en Flutter

Edita el archivo `lib/utils/constants.dart` y actualiza la URL base:

```dart
class ApiConstants {
  // Cambia esto a la URL de tu API
  static const String baseUrl = 'http://localhost:8000/api';
  // Para Android Emulator usa: 'http://10.0.2.2:8000/api'
  // Para dispositivo físico usa tu IP local: 'http://192.168.x.x:8000/api'
}
```

**Nota importante:**
- **Emulador Android**: Usa `http://10.0.2.2:8000/api`
- **Dispositivo físico**: Usa tu IP local (ej: `http://192.168.1.10:8000/api`)
- **iOS Simulator**: Usa `http://localhost:8000/api`

### 3. Instalar dependencias de Flutter

```bash
flutter pub get
```

### 4. Ejecutar la aplicación

```bash
flutter run
```

## Dependencias Principales

```yaml
dependencies:
  provider: ^6.1.1              # Gestión de estado
  http: ^1.2.0                  # Peticiones HTTP
  shared_preferences: ^2.2.2    # Almacenamiento local
  intl: ^0.19.0                 # Formateo de fechas
  cached_network_image: ^3.3.1  # Caché de imágenes
```

## Funcionalidades

### 📦 Productos
- Lista de productos con imágenes
- Búsqueda por nombre o descripción
- Filtro por categoría
- Detalle del producto
- Control de stock en tiempo real

### 🛒 Carrito de Compras
- Agregar productos al carrito
- Actualizar cantidades
- Eliminar productos
- Cálculo automático del total
- Validación de stock

### 📋 Órdenes
- Crear pedidos desde el carrito
- Seleccionar dirección de envío
- Elegir método de pago (efectivo, tarjeta, transferencia)
- Ver historial de pedidos
- Detalle de cada pedido con estado

## API Endpoints Utilizados

- `GET /api/products` - Listar productos
- `GET /api/products/{id}` - Obtener producto
- `GET /api/categories` - Listar categorías
- `GET /api/cart/{user_id}` - Obtener carrito
- `POST /api/cart/{user_id}/items` - Agregar al carrito
- `PUT /api/cart/{user_id}/items/{product_id}` - Actualizar cantidad
- `DELETE /api/cart/{user_id}/items/{product_id}` - Eliminar del carrito
- `POST /api/orders/{user_id}` - Crear orden
- `GET /api/orders/user/{user_id}` - Obtener órdenes del usuario
- `GET /api/orders/{order_id}` - Obtener orden específica

## Solución de Problemas

### Error de conexión con la API

1. Verifica que la API esté ejecutándose en `http://localhost:8000`
2. Asegúrate de usar la URL correcta según el dispositivo:
   - Android Emulator: `10.0.2.2:8000`
   - Dispositivo físico: IP de tu computadora en la red local
3. Verifica que el firewall no esté bloqueando la conexión

### Problemas con imágenes

Si las imágenes no cargan, asegúrate de que:
- Las URLs de las imágenes en la base de datos sean válidas
- Las imágenes sean accesibles desde el dispositivo
- El dispositivo tenga conexión a internet

## Próximas Mejoras

- [ ] Autenticación de usuarios
- [ ] Favoritos/Wishlist
- [ ] Calificaciones y reseñas
- [ ] Notificaciones push
- [ ] Modo offline
- [ ] Pagos integrados

## Licencia

Este proyecto fue desarrollado con fines educativos.
