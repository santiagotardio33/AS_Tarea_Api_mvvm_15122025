import '../models/order_model.dart';
import '../utils/constants.dart';
import 'api_service.dart';

class OrderService {
  final ApiService _apiService = ApiService();

  Future<Order> createOrder(
    String userId,
    String shippingAddress,
    String paymentMethod,
  ) async {
    try {
      final response = await _apiService.post(
        '${ApiConstants.orders}/$userId',
        body: {
          'shipping_address': shippingAddress,
          'payment_method': paymentMethod,
        },
      );
      return Order.fromJson(response);
    } catch (e) {
      throw Exception('Error al crear orden: $e');
    }
  }

  Future<List<Order>> getUserOrders(String userId) async {
    try {
      final response = await _apiService.get('${ApiConstants.orders}/$userId');

      if (response is List) {
        return response.map((json) => Order.fromJson(json)).toList();
      }
      return [];
    } catch (e) {
      throw Exception('Error al obtener órdenes: $e');
    }
  }

  Future<Order> getOrder(String orderId) async {
    try {
      final response = await _apiService.get('${ApiConstants.orders}/$orderId');
      return Order.fromJson(response);
    } catch (e) {
      throw Exception('Error al obtener orden: $e');
    }
  }
}
