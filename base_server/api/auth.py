from fastapi import APIRouter,Depends,HTTPException, status, Response
from pydantic import BaseModel
from pydantic import Field, field_validator
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from core.security import get_password_hash, verify_password, create_access_token,oauth2_scheme_from_cookie,get_current_user
from core.config import Settings
from datetime import timedelta
from schemas.response import ApiResponse
from jose import JWTError, jwt
from core.config import settings

router = APIRouter(tags=["用户管理"], prefix="/api/auth")


# 用户请求模型
class userReqest(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")

    @field_validator("username")
    def check_username_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("username不能为空")
        if len(v.strip()) < 3:
            raise ValueError("username长度必须至少3个字符")
        return v.strip()

    @field_validator("password")
    def check_password_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("password不能为空")
        if len(v.strip()) < 6:
            raise ValueError("password长度必须至少6个字符")
        return v.strip()


# # 登录响应模型（返回Token和用户信息）
class LoginResponse(BaseModel):
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field("bearer", description="令牌类型")
    userinfo: dict = Field(..., description="用户信息", example={"username": "testuser", "userid": 1})


class RegisterResponse(BaseModel):
    content: str = Field(..., description="注册结果")
    username: str = Field(..., description="注册的用户名")


@router.post("/register", response_model=ApiResponse[RegisterResponse], status_code=status.HTTP_201_CREATED)
async def register(user_request: userReqest, db: Session = Depends(get_db)):
    """用户注册接口：写入数据库+密码加密"""
    # 检查用户名是否已存在
    existing_user = db.query(User).filter(User.username == user_request.username).first()
    if existing_user:
        return ApiResponse(
            code=status.HTTP_400_BAD_REQUEST,
            msg="Username already registered",
            data=None
        )
    
    # 创建新用户对象，密码加密
    new_user = User(
        username=user_request.username,
        hashed_password=get_password_hash(user_request.password)
    )
    print(f"注册新用户: {new_user.username}, 加密密码: {new_user.hashed_password}")
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return ApiResponse(
        data=RegisterResponse(
            content="注册成功",
            username=user_request.username
        )
    )



@router.post("/login", response_model=ApiResponse[LoginResponse])
async def login(user: userReqest, db: Session = Depends(get_db)):
    """用户登录接口：验证用户名密码，返回JWT Token"""

    # 1. 从数据库查询用户
    user_db = db.query(User).filter(User.username == user.username).first()
    if not user or not verify_password(user.password, user_db.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    
    # 3. 生成JWT Token（包含用户名作为sub）
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)  # 设置Token过期时间
    access_token = create_access_token(
        data={"sub": user.username},  # 这里我们把用户名放在sub字段，方便后续验证Token时获取用户信息
        expires_delta=access_token_expires  # 设置Token过期时间
    )
    return ApiResponse(
        data=LoginResponse(
            access_token=access_token,
            token_type="bearer",
            userinfo={"username": user.username, "id": user_db.id}
        )
    )

@router.get("/me", response_model=dict)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """示例：获取当前登录用户信息（必须带Token访问）"""
    return {"id": current_user.id,"username": current_user.username, "created_at": current_user.created_at}


# 2. 刷新令牌接口
@router.post("/refresh-token")
async def refresh_token(
    db: Session = Depends(get_db),
    refresh_token: str = Depends(oauth2_scheme_from_cookie)  # 自定义从Cookie获取令牌
):
    """通过刷新令牌获取新的访问令牌"""
    try:
        payload = jwt.decode(
            refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        # 验证是刷新令牌
        if payload.get("type")!= "refresh":
            raise HTTPException(status_code=401, detail="无效的刷新令牌类型")
        
        username = payload.get("sub")
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(status_code=401, detail="用户不存在")
        
        # 生成新的访问令牌
        new_access_token = create_access_token(
            data={"sub": username},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        return {"access_token": new_access_token, "token_type": "bearer"}
    except JWTError:
        raise HTTPException(status_code=401, detail="无效的刷新令牌")

# 3. 登出接口（清除Cookie）
@router.post("/logout")
async def logout(response: Response):
    """登出：清除刷新令牌Cookie"""
    response.delete_cookie("refresh_token")
    return {"detail": "登出成功"}