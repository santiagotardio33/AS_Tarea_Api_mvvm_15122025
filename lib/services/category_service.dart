import '../models/category_model.dart';
import '../utils/constants.dart';
import 'api_service.dart';

class CategoryService {
  final ApiService _apiService = ApiService();

  Future<List<Category>> getCategories() async {
    try {
      final response = await _apiService.get(ApiConstants.categories);

      if (response is List) {
        return response.map((json) => Category.fromJson(json)).toList();
      }
      return [];
    } catch (e) {
      throw Exception('Error al obtener categorías: $e');
    }
  }

  Future<Category> getCategory(String categoryId) async {
    try {
      final response = await _apiService.get('${ApiConstants.categories}/$categoryId');
      return Category.fromJson(response);
    } catch (e) {
      throw Exception('Error al obtener categoría: $e');
    }
  }
}
