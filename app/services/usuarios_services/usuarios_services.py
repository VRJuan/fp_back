from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user.user_model import User
from app.models.role.role_model import Role
from fastapi import HTTPException

def get_all_users_service(filters: dict):
    """
    Retorna todos los usuarios aplicando filtros opcionales.
    La conexión a la DB se maneja aquí, no en la ruta.
    """
    db: Session = SessionLocal()
    try:
        query = db.query(User, Role).outerjoin(Role, Role.id == User.role)

        # Filtros dinámicos
        if filters.get("id"):
            query = query.filter(User.id == filters["id"])
        if filters.get("principal_name"):
            query = query.filter(User.principal_name.ilike(f"%{filters['principal_name']}%"))
        if filters.get("email"):
            query = query.filter(User.email.ilike(f"%{filters['email']}%"))
        # if filters.get("job_title"):
        #     query = query.filter(User.job_title.ilike(f"%{filters['job_title']}%"))
        # if filters.get("role_id"):
        #     query = query.filter(User.role == filters["role_id"])

        users = query.all()

        result = []
        for user, role in users:
            result.append({
                "id": user.id,
                "principal_name": user.principal_name,
                "email": user.email,
                "job_title": user.job_title,
                "role_id": user.role,
                "role": role.name if role else None,
                "joining_date": user.joining_date,
                "password_configured": bool(user.password_hash),
            })
        return result
    finally:
        db.close()


def update_user_profile_service(user_id: int, update_data: dict, db: Session):
    """
    Actualiza el perfil del usuario.
    Valida que username y email no existan en otros usuarios.
    """
    # Obtener el usuario actual
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Validar que el nuevo username no exista (excepto si es el mismo)
    if "principal_name" in update_data:
        new_username = update_data["principal_name"]
        existing_user = db.query(User).filter(
            User.principal_name == new_username,
            User.id != user_id
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Este nombre de usuario ya existe")
    
    # Validar que el nuevo email no exista (excepto si es el mismo)
    if "email" in update_data:
        new_email = update_data["email"]
        existing_user = db.query(User).filter(
            User.email == new_email,
            User.id != user_id
        ).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Este correo ya está registrado")
    
    # Actualizar los campos
    for key, value in update_data.items():
        if hasattr(user, key) and value is not None:
            setattr(user, key, value)
    
    try:
        db.commit()
        db.refresh(user)
        return {
            "id": user.id,
            "principal_name": user.principal_name,
            "email": user.email,
            "display_name": user.display_name,
            "job_title": user.job_title,
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error al actualizar perfil: {str(e)}")
