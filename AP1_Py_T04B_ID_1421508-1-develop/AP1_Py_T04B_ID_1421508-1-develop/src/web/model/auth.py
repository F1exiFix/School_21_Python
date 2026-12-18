from pydantic import BaseModel

class SignUpRequestModel(BaseModel):
    login: str
    password: str