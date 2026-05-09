from sqlalchemy.orm import Session
from app.models.user.user_model import User
from app.models.role.role_model import Role, Permission
from datetime import datetime, timezone, timedelta

def create_or_update_user(db: Session, user_data: dict) -> User:
    """
    Crea o actualiza un usuario en la base de datos y le asigna su rol y permisos.
    """

    email = user_data.get("mail")  
    principal_name = user_data.get("displayName")
    surname = user_data.get("surname")  
    display_name = user_data.get("givenName")      
    job_title = user_data.get("jobTitle")    
    joining_date = datetime.now(timezone.utc) - timedelta(hours=5)  

    #  Buscar el ID del rol "Guest" en la base de datos
    guest_role = db.query(Role).filter(Role.name == "Guest").first()

    # 🚀 Si no existe el rol "Guest", crearlo automáticamente
    if not guest_role:
        guest_role = Role(name="Guest", description="Rol predeterminado: Guest", active=True)
        db.add(guest_role)
        db.commit()
        db.refresh(guest_role)

    default_role_id = guest_role.id  

    #  Buscar usuario por email
    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        # 🟢 Actualizar información del usuario existente
        existing_user.principal_name = principal_name
        existing_user.surname = surname
        existing_user.display_name = display_name        
        existing_user.job_title = job_title               
        existing_user.joining_date = joining_date
        db.commit()
        db.refresh(existing_user)

        #  Obtener el rol basado en el `role_id` del usuario
        role = db.query(Role).filter(Role.id == existing_user.role).first()
        existing_user.role_name = role.name if role else "Guest"

        #  Obtener permisos asociados al rol
        permissions = db.query(Permission.name).join(Role.permissions).filter(Role.id == existing_user.role).all()
        existing_user.permissions = [perm[0] for perm in permissions] if permissions else []

        return existing_user

    #  Si no existe el usuario, crearlo con el rol "Guest"
    new_user = User(
        email=email,
        principal_name=principal_name,
        surname=surname,
        display_name=display_name,            
        job_title=job_title,            
        role=default_role_id,
        joining_date=joining_date
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Obtener el rol basado en el `role_id` del usuario
    role = db.query(Role).filter(Role.id == new_user.role).first()
    new_user.role_name = role.name if role else "Guest"

    # Obtener permisos asociados al rol
    permissions = db.query(Permission.name).join(Role.permissions).filter(Role.id == new_user.role).all()
    new_user.permissions = [perm[0] for perm in permissions] if permissions else []

    return new_user
