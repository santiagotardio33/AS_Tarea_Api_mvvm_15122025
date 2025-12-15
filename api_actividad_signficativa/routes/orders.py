from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime
from bson import ObjectId
import random
from config.database import get_database
from models.schemas import OrderCreate, OrderUpdate, OrderResponse, OrderItem

router = APIRouter()

def generate_order_number():
    """Generar número de orden único"""
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    random_num = random.randint(1000, 9999)
    return f"ORD-{timestamp}-{random_num}"

@router.post("/{user_id}", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    user_id: str,
    order_data: OrderCreate
):
    """Crear una orden desde el carrito del usuario"""
    db = await get_database()
    
    # Obtener carrito del usuario
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart or not cart.get("items"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El carrito está vacío"
        )
    
    # Preparar items de la orden y verificar stock
    order_items = []
    total = 0.0
    
    for cart_item in cart["items"]:
        # Obtener producto
        product = await db.products.find_one({
            "_id": ObjectId(cart_item["product_id"]),
            "is_active": True
        })
        
        if not product:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Producto {cart_item['product_id']} no disponible"
            )
        
        # Verificar stock
        if product["stock"] < cart_item["quantity"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stock insuficiente para {product['name']}. Disponible: {product['stock']}"
            )
        
        # Calcular subtotal
        subtotal = cart_item["quantity"] * product["price"]
        total += subtotal
        
        # Agregar item a la orden
        order_items.append({
            "product_id": cart_item["product_id"],
            "product_name": product["name"],
            "quantity": cart_item["quantity"],
            "price": product["price"],
            "subtotal": subtotal
        })
        
        # Reducir stock del producto
        await db.products.update_one(
            {"_id": ObjectId(cart_item["product_id"])},
            {
                "$inc": {"stock": -cart_item["quantity"]},
                "$set": {"updated_at": datetime.utcnow()}
            }
        )
    
    # Crear orden
    order = {
        "user_id": user_id,
        "order_number": generate_order_number(),
        "items": order_items,
        "total": total,
        "status": "confirmed",  # Automáticamente confirmada para simulación
        "shipping_address": order_data.shipping_address,
        "payment_method": order_data.payment_method,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    
    result = await db.orders.insert_one(order)
    created_order = await db.orders.find_one({"_id": result.inserted_id})
    
    # Limpiar carrito
    await db.carts.update_one(
        {"user_id": user_id},
        {
            "$set": {
                "items": [],
                "total": 0.0,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    return OrderResponse(
        _id=str(created_order["_id"]),
        **{k: v for k, v in created_order.items() if k != "_id"}
    )

@router.get("/{user_id}", response_model=List[OrderResponse])
async def get_user_orders(
    user_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[str] = None
):
    """Obtener las órdenes del usuario"""
    db = await get_database()
    
    # Construir filtros
    filters = {"user_id": user_id}
    
    if status:
        filters["status"] = status
    
    # Obtener órdenes
    cursor = db.orders.find(filters).skip(skip).limit(limit).sort("created_at", -1)
    orders = await cursor.to_list(length=limit)
    
    return [
        OrderResponse(
            _id=str(order["_id"]),
            **{k: v for k, v in order.items() if k != "_id"}
        )
        for order in orders
    ]

@router.get("/{user_id}/order/{order_id}", response_model=OrderResponse)
async def get_order(
    user_id: str,
    order_id: str
):
    """Obtener una orden específica del usuario"""
    if not ObjectId.is_valid(order_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de orden inválido"
        )
    
    db = await get_database()
    
    order = await db.orders.find_one({
        "_id": ObjectId(order_id),
        "user_id": user_id
    })
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orden no encontrada"
        )
    
    return OrderResponse(
        _id=str(order["_id"]),
        **{k: v for k, v in order.items() if k != "_id"}
    )

@router.patch("/{user_id}/order/{order_id}", response_model=OrderResponse)
async def update_order_status(
    user_id: str,
    order_id: str,
    order_update: OrderUpdate
):
    """Actualizar el estado de una orden"""
    if not ObjectId.is_valid(order_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de orden inválido"
        )
    
    db = await get_database()
    
    # Buscar orden
    order = await db.orders.find_one({
        "_id": ObjectId(order_id),
        "user_id": user_id
    })
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Orden no encontrada"
        )
    
    # Solo permitir cancelación si está en estado 'pending'
    if order_update.status == "cancelled":
        if order["status"] != "pending":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Solo se pueden cancelar órdenes en estado 'pending'"
            )
        
        # Devolver stock a los productos
        for item in order["items"]:
            await db.products.update_one(
                {"_id": ObjectId(item["product_id"])},
                {
                    "$inc": {"stock": item["quantity"]},
                    "$set": {"updated_at": datetime.utcnow()}
                }
            )
    
    # Actualizar orden
    await db.orders.update_one(
        {"_id": ObjectId(order_id)},
        {
            "$set": {
                "status": order_update.status,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    updated_order = await db.orders.find_one({"_id": ObjectId(order_id)})
    
    return OrderResponse(
        _id=str(updated_order["_id"]),
        **{k: v for k, v in updated_order.items() if k != "_id"}
    )
