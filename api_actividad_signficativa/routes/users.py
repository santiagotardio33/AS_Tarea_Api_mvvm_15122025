from fastapi import APIRouter, Depends, HTTPException, status
from config.database import get_database
from models.schemas import UserResponse, UserUpdate, UserInDB
from utils.security import get_current_active_user

router = APIRouter()

@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(current_user: UserInDB = Depends(get_current_active_user)):
    """Obtener perfil del usuario autenticado"""
    return UserResponse(
        _id=str(current_user.id),
        email=current_user.email,
        full_name=current_user.full_name,
        phone=current_user.phone,
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )

@router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    user_update: UserUpdate,
    current_user: UserInDB = Depends(get_current_active_user)
):
    """Actualizar perfil del usuario autenticado"""
    db = await get_database()
    
    # Preparar datos para actualizar
    update_data = {k: v for k, v in user_update.model_dump().items() if v is not None}
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No hay datos para actualizar"
        )
    
    # Verificar si el email ya existe (si se está actualizando)
    if "email" in update_data and update_data["email"] != current_user.email:
        existing_user = await db.users.find_one({"email": update_data["email"]})
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El email ya está en uso"
            )
    
    # Actualizar usuario
    await db.users.update_one(
        {"_id": current_user.id},
        {"$set": update_data}
    )
    
    updated_user = await db.users.find_one({"_id": current_user.id})
    
    return UserResponse(
        _id=str(updated_user["_id"]),
        email=updated_user["email"],
        full_name=updated_user["full_name"],
        phone=updated_user.get("phone"),
        is_active=updated_user["is_active"],
        created_at=updated_user["created_at"]
    )
