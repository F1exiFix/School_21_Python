from pydantic import BaseModel

class JwtRequest(BaseModel):
    login: str
    password: str

class JwtResponse(BaseModel):
    type: str
    accessToken: str
    refreshToken: str

class RefreshJwtRequest(BaseModel):
    refreshToken: str