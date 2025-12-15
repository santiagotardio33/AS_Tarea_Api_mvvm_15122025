import '../models/product_model.dart';
import '../utils/constants.dart';
import 'api_service.dart';

class ProductService {
  final ApiService _apiService = ApiService();

  Future<List<Product>> getProducts({
    int skip = 0,
    int limit = 10,
    String? categoryId,
    String? search,
    double? minPrice,
    double? maxPrice,
  }) async {
    try {
      Map<String, String> queryParams = {
        'skip': skip.toString(),
        'limit': limit.toString(),
      };

      if (categoryId != null) queryParams['category_id'] = categoryId;
      if (search != null) queryParams['search'] = search;
      if (minPrice != null) queryParams['min_price'] = minPrice.toString();
      if (maxPrice != null) queryParams['max_price'] = maxPrice.toString();

      final response = await _apiService.get(
        ApiConstants.products,
        queryParams: queryParams,
      );

      if (response is List) {
        return response.map((json) => Product.fromJson(json)).toList();
      }
      return [];
    } catch (e) {
      throw Exception('Error al obtener productos: $e');
    }
  }

  Future<Product> getProduct(String productId) async {
    try {
      final response = await _apiService.get('${ApiConstants.products}/$productId');
      return Product.fromJson(response);
    } catch (e) {
      throw Exception('Error al obtener producto: $e');
    }
  }

  Future<List<Product>> searchProducts(String query) async {
    return getProducts(search: query);
  }

  Future<List<Product>> getProductsByCategory(String categoryId) async {
    return getProducts(categoryId: categoryId);
  }
}
