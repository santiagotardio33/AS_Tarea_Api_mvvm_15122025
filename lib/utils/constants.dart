import 'package:flutter/material.dart';

class ApiConstants {
  // Para Android Emulator usa 10.0.2.2 en lugar de localhost
  static const String baseUrl = 'http://10.0.2.2:8000/api';
  
  // Endpoints
  static const String products = '/products';
  static const String categories = '/categories';
  static const String cart = '/cart';
  static const String orders = '/orders';
}

class AppColors {
  static const primary = Color(0xFFE53935);
  static const secondary = Color(0xFFFF5252);
  static const accent = Color(0xFFFF1744);
  static const success = Color(0xFF4CAF50);
  static const warning = Color(0xFFFF9800);
  static const dark = Color(0xFF212121);
  static const light = Color(0xFFF5F5F5);
  static const cardBg = Color(0xFFFFFFFF);
}

class AppStrings {
  static const String appName = 'E-Commerce';
  static const String noProducts = 'No hay productos disponibles';
  static const String addedToCart = 'Producto agregado al carrito';
  static const String error = 'Error';
  static const String loading = 'Cargando...';
}
