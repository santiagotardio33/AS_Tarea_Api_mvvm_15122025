import '../models/cart_model.dart';
import '../utils/constants.dart';
import 'api_service.dart';

class CartService {
  final ApiService _apiService = ApiService();

  Future<Cart> getCart(String userId) async {
    try {
      final response = await _apiService.get('${ApiConstants.cart}/$userId');
      return Cart.fromJson(response);
    } catch (e) {
      throw Exception('Error al obtener carrito: $e');
    }
  }

  Future<Cart> addToCart(String userId, String productId, int quantity) async {
    try {
      final response = await _apiService.post(
        '${ApiConstants.cart}/$userId/items',
        body: {
          'product_id': productId,
          'quantity': quantity,
        },
      );
      return Cart.fromJson(response);
    } catch (e) {
      throw Exception('Error al agregar al carrito: $e');
    }
  }

  Future<Cart> updateCartItem(String userId, String productId, int quantity) async {
    try {
      final response = await _apiService.put(
        '${ApiConstants.cart}/$userId/items/$productId',
        body: {'quantity': quantity},
      );
      return Cart.fromJson(response);
    } catch (e) {
      throw Exception('Error al actualizar carrito: $e');
    }
  }

  Future<Cart> removeFromCart(String userId, String productId) async {
    try {
      final response = await _apiService.delete(
        '${ApiConstants.cart}/$userId/items/$productId',
      );
      return Cart.fromJson(response);
    } catch (e) {
      throw Exception('Error al eliminar del carrito: $e');
    }
  }

  Future<void> clearCart(String userId) async {
    try {
      await _apiService.delete('${ApiConstants.cart}/$userId');
    } catch (e) {
      throw Exception('Error al limpiar carrito: $e');
    }
  }
}
