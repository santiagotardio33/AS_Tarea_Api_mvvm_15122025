from fastapi import APIRouter, HTTPException, status
from datetime import datetime
from bson import ObjectId
from config.database import get_database
from models.schemas import CartResponse, AddToCart, CartItem

router = APIRouter()

@router.get("/{user_id}", response_model=CartResponse)
async def get_cart(user_id: str):
    """Obtener el carrito del usuario"""
    db = await get_database()
    
    # Buscar carrito del usuario
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart:
        # Crear carrito vacío si no existe
        new_cart = {
            "user_id": user_id,
            "items": [],
            "total": 0.0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        result = await db.carts.insert_one(new_cart)
        cart = await db.carts.find_one({"_id": result.inserted_id})
    
    return CartResponse(
        _id=str(cart["_id"]),
        **{k: v for k, v in cart.items() if k != "_id"}
    )

@router.post("/{user_id}/items", response_model=CartResponse)
async def add_to_cart(
    user_id: str,
    item: AddToCart
):
    """Agregar un producto al carrito"""
    db = await get_database()
    
    # Verificar que el producto existe y está activo
    if not ObjectId.is_valid(item.product_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de producto inválido"
        )
    
    product = await db.products.find_one({
        "_id": ObjectId(item.product_id),
        "is_active": True
    })
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado o no disponible"
        )
    
    # Verificar stock disponible
    if product["stock"] < item.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stock insuficiente. Disponible: {product['stock']}"
        )
    
    # Buscar o crear carrito
    cart = await db.carts.find_one({"user_id": user_id})
    
    if not cart:
        cart = {
            "user_id": user_id,
            "items": [],
            "total": 0.0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        result = await db.carts.insert_one(cart)
        cart["_id"] = result.inserted_id
    
    # Verificar si el producto ya está en el carrito
    existing_item_index = None
    for idx, cart_item in enumerate(cart["items"]):
        if cart_item["product_id"] == item.product_id:
            existing_item_index = idx
            break
    
    if existing_item_index is not None:
        # Actualizar cantidad
        new_quantity = cart["items"][existing_item_index]["quantity"] + item.quantity
        
        # Verificar stock para la nueva cantidad
        if product["stock"] < new_quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stock insuficiente. Disponible: {product['stock']}"
            )
        
        cart["items"][existing_item_index]["quantity"] = new_quantity
    else:
        # Agregar nuevo item
        new_item = {
            "product_id": item.product_id,
            "quantity": item.quantity,
            "price": product["price"]
        }
        cart["items"].append(new_item)
    
    # Calcular total
    total = sum(item["quantity"] * item["price"] for item in cart["items"])
    
    # Actualizar carrito
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {
            "$set": {
                "items": cart["items"],
                "total": total,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    updated_cart = await db.carts.find_one({"_id": cart["_id"]})
    
    return CartResponse(
        _id=str(updated_cart["_id"]),
        **{k: v for k, v in updated_cart.items() if k != "_id"}
    )

@router.put("/{user_id}/items/{product_id}", response_model=CartResponse)
async def update_cart_item(
    user_id: str,
    product_id: str,
    quantity: int
):
    """Actualizar la cantidad de un producto en el carrito"""
    if quantity < 1:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La cantidad debe ser mayor a 0"
        )
    
    db = await get_database()
    
    # Buscar carrito
    cart = await db.carts.find_one({"user_id": str(current_user.id)})
    
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrito no encontrado"
        )
    
    # Buscar item en el carrito
    item_found = False
    for item in cart["items"]:
        if item["product_id"] == product_id:
            # Verificar stock
            product = await db.products.find_one({"_id": ObjectId(product_id)})
            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Producto no encontrado"
                )
            
            if product["stock"] < quantity:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Stock insuficiente. Disponible: {product['stock']}"
                )
            
            item["quantity"] = quantity
            item_found = True
            break
    
    if not item_found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado en el carrito"
        )
    
    # Calcular total
    total = sum(item["quantity"] * item["price"] for item in cart["items"])
    
    # Actualizar carrito
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {
            "$set": {
                "items": cart["items"],
                "total": total,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    updated_cart = await db.carts.find_one({"_id": cart["_id"]})
    
    return CartResponse(
        _id=str(updated_cart["_id"]),
        **{k: v for k, v in updated_cart.items() if k != "_id"}
    )

@router.delete("/{user_id}/items/{product_id}", response_model=CartResponse)
async def remove_from_cart(
    user_id: str,
    product_id: str
):
    """Eliminar un producto del carrito"""
    db = await get_database()
    
    # Buscar carrito
    cart = await db.carts.find_one({"user_id": str(current_user.id)})
    
    if not cart:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Carrito no encontrado"
        )
    
    # Eliminar item del carrito
    original_length = len(cart["items"])
    cart["items"] = [item for item in cart["items"] if item["product_id"] != product_id]
    
    if len(cart["items"]) == original_length:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Producto no encontrado en el carrito"
        )
    
    # Calcular total
    total = sum(item["quantity"] * item["price"] for item in cart["items"])
    
    # Actualizar carrito
    await db.carts.update_one(
        {"_id": cart["_id"]},
        {
            "$set": {
                "items": cart["items"],
                "total": total,
                "updated_at": datetime.utcnow()
            }
        }
    )
    
    updated_cart = await db.carts.find_one({"_id": cart["_id"]})
    
    return CartResponse(
        _id=str(updated_cart["_id"]),
        **{k: v for k, v in updated_cart.items() if k != "_id"}
    )

@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def clear_cart(user_id: str):
    """Vaciar el carrito"""
    db = await get_database()
    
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
    
    return None
