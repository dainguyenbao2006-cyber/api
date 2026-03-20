from fastapi import FastAPI , Depends ,HTTPException , status
from sqlalchemy.orm import Session
import models , schemas , utils
from auth_database import get_db
from jose import jwt
from datetime import datetime, timedelta , timezone
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm 
from jose import JWTError

SECRET_KEY = "fEj-UItvlD1YfaCdAPkNONSQ7kKg17_DjnL9fXq40Tw"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Helper function taht takes user data
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

app = FastAPI()

@app.post("/register")
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # check the user exit or not
    existing_user = db.query(models.User).filter(models.User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    # hash password
    hashed_password = utils.get_password_hash(user.password)
    # create new user
    new_user = models.User(
        username=user.username,
        password=hashed_password,
        email=user.email,
        role = user.role
    )
    # save user to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    # return user data
    return {'id' : new_user.id , 'username' : new_user.username , 'email' : new_user.email , 'role' : new_user.role}

@app.post("/login")
def login(form_data : OAuth2PasswordRequestForm = Depends() , db: Session = Depends(get_db)) :
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user :
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username")
    if not utils.verify_password(form_data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid password")
    token_data = {"sub": user.username , "role" : user.role}
    access_token = create_access_token(data=token_data)
    return {"access_token": access_token, "token_type": "bearer"}

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role : str = payload.get("role")
        if username is None or role is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    return {"username": username , "role" : role}

@app.get("/protected")
def protected_route(current_user: dict = Depends(get_current_user)):
    return {"message": f"Hello, {current_user['username']}! You have access to this protected route."}

def require_roles(allowed_roles: list[str]) :
    def role_check(current_user: dict = Depends(get_current_user)):
        user_role = current_user.get("role")
        if user_role not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        return current_user
    return role_check

@app.get("/profile")
def profile(current_user: dict = Depends(require_roles(['user','admin']))):
    return {"message" : f"Profile of {current_user['username']} ({current_user['role']})"}

@app.get("/user/dasboard")
def user_dashboard(current_user: dict = Depends(require_roles(['user']))):
    return {"message" : "Welcom user"}

@app.get("/admin/dashboard")
def admin_dashboard(current_user: dict = Depends(require_roles(['admin']))):
    return {"message" : "Welcom admin"}