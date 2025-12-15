import '../models/product_model.dart';
import '../models/category_model.dart';
import '../utils/constants.dart';
import 'api_service.dart';

class AdminService {
  final ApiService _apiService = ApiService();

  
  Future<Category> createCategory(String name, String? description, String? imageUrl) async {
    try {
      final response = await _apiService.post(
        '${ApiConstants.categories}/',  // Added trailing slash
        body: {
          'name': name,
          if (description != null) 'description': description,
          if (imageUrl != null) 'image_url': imageUrl,
        },
      );
      return Category.fromJson(response);
    } catch (e) {
      throw Exception('Error al crear categoría: $e');
    }
  }

  Future<Category> updateCategory(
    String categoryId,
    String? name,
    String? description,
    String? imageUrl,
  ) async {
    try {
      final Map<String, dynamic> body = {};
      if (name != null) body['name'] = name;
      if (description != null) body['description'] = description;
      if (imageUrl != null) body['image_url'] = imageUrl;

      final response = await _apiService.put(
        '${ApiConstants.categories}/$categoryId',
        body: body,
      );
      return Category.fromJson(response);
    } catch (e) {
      throw Exception('Error al actualizar categoría: $e');
    }
  }

  Future<void> deleteCategory(String categoryId) async {
    try {
      await _apiService.delete('${ApiConstants.categories}/$categoryId');
    } catch (e) {
      throw Exception('Error al eliminar categoría: $e');
    }
  }


  Future<Product> createProduct({
    required String name,
    required String description,
    required double price,
    required int stock,
    required String categoryId,
    String? imageUrl,
    List<String>? images,
  }) async {
    try {
      final response = await _apiService.post(
        '${ApiConstants.products}/',  // Added trailing slash
        body: {
          'name': name,
          'description': description,
          'price': price,
          'stock': stock,
          'category_id': categoryId,
          if (imageUrl != null) 'image_url': imageUrl,
          if (images != null) 'images': images,
          'is_active': true,
        },
      );
      return Product.fromJson(response);
    } catch (e) {
      throw Exception('Error al crear producto: $e');
    }
  }

  Future<Product> updateProduct(
    String productId, {
    String? name,
    String? description,
    double? price,
    int? stock,
    String? categoryId,
    String? imageUrl,
    List<String>? images,
    bool? isActive,
  }) async {
    try {
      final Map<String, dynamic> body = {};
      if (name != null) body['name'] = name;
      if (description != null) body['description'] = description;
      if (price != null) body['price'] = price;
      if (stock != null) body['stock'] = stock;
      if (categoryId != null) body['category_id'] = categoryId;
      if (imageUrl != null) body['image_url'] = imageUrl;
      if (images != null) body['images'] = images;
      if (isActive != null) body['is_active'] = isActive;

      final response = await _apiService.put(
        '${ApiConstants.products}/$productId',
        body: body,
      );
      return Product.fromJson(response);
    } catch (e) {
      throw Exception('Error al actualizar producto: $e');
    }
  }

  Future<void> deleteProduct(String productId) async {
    try {
      await _apiService.delete('${ApiConstants.products}/$productId');
    } catch (e) {
      throw Exception('Error al eliminar producto: $e');
    }
  }
}
