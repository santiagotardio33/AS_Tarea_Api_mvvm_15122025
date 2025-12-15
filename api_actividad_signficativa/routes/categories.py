from fastapi import APIRouter, HTTPException, status, Query
from typing import List
from datetime import datetime
from bson import ObjectId
from config.database import get_database
from models.schemas import CategoryCreate, CategoryUpdate, CategoryResponse

router = APIRouter()

@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_category(category: CategoryCreate):
    """Crear una nueva categoría"""
    db = await get_database()
    
    # Verificar si la categoría ya existe
    existing_category = await db.categories.find_one({"name": category.name})
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe una categoría con ese nombre"
        )
    
    # Crear categoría
    category_dict = category.model_dump()
    category_dict["created_at"] = datetime.utcnow()
    
    result = await db.categories.insert_one(category_dict)
    created_category = await db.categories.find_one({"_id": result.inserted_id})
    
    return CategoryResponse(
        _id=str(created_category["_id"]),
        **{k: v for k, v in created_category.items() if k != "_id"}
    )

@router.get("/", response_model=List[CategoryResponse])
async def get_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100)
):
    """Obtener lista de categorías"""
    db = await get_database()
    
    cursor = db.categories.find().skip(skip).limit(limit).sort("name", 1)
    categories = await cursor.to_list(length=limit)
    
    return [
        CategoryResponse(
            _id=str(category["_id"]),
            **{k: v for k, v in category.items() if k != "_id"}
        )
        for category in categories
    ]

@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(category_id: str):
    """Obtener una categoría por ID"""
    if not ObjectId.is_valid(category_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de categoría inválido"
        )
    
    db = await get_database()
    category = await db.categories.find_one({"_id": ObjectId(category_id)})
    
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada"
        )
    
    return CategoryResponse(
        _id=str(category["_id"]),
        **{k: v for k, v in category.items() if k != "_id"}
    )

@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: str,
    category_update: CategoryUpdate
):
    """Actualizar una categoría"""
    if not ObjectId.is_valid(category_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de categoría inválido"
        )
    
    db = await get_database()
    
    # Verificar que la categoría existe
    existing_category = await db.categories.find_one({"_id": ObjectId(category_id)})
    if not existing_category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada"
        )
    
    # Preparar datos para actualizar
    update_data = {k: v for k, v in category_update.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay datos para actualizar"
        )
    
    # Verificar si el nuevo nombre ya existe
    if "name" in update_data and update_data["name"] != existing_category["name"]:
        name_exists = await db.categories.find_one({"name": update_data["name"]})
        if name_exists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ya existe una categoría con ese nombre"
            )
    
    # Actualizar categoría
    await db.categories.update_one(
        {"_id": ObjectId(category_id)},
        {"$set": update_data}
    )
    
    updated_category = await db.categories.find_one({"_id": ObjectId(category_id)})
    
    return CategoryResponse(
        _id=str(updated_category["_id"]),
        **{k: v for k, v in updated_category.items() if k != "_id"}
    )

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(category_id: str):
    """Eliminar una categoría"""
    if not ObjectId.is_valid(category_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="ID de categoría inválido"
        )
    
    db = await get_database()
    
    # Verificar que la categoría existe
    category = await db.categories.find_one({"_id": ObjectId(category_id)})
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Categoría no encontrada"
        )
    
    # Verificar si hay productos asociados
    products_count = await db.products.count_documents({"category_id": category_id})
    if products_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se puede eliminar la categoría porque tiene {products_count} producto(s) asociado(s)"
        )
    
    # Eliminar categoría
    await db.categories.delete_one({"_id": ObjectId(category_id)})
    
    return None
