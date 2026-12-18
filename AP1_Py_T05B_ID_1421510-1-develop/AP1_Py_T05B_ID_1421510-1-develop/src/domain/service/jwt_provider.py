from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
import uuid

class JwtProvider:
    def generate_access_token(self, user_id: uuid.UUID) -> str:
        return create_access_token(identity=str(user_id), additional_claims={"uuid": str(user_id)})

    def generate_refresh_token(self, user_id: uuid.UUID) -> str:
        return create_refresh_token(identity=str(user_id), additional_claims={"uuid": str(user_id)})

    def validate_access_token(self, token: str) -> bool:
        try:
            decode_token(token)
            return True
        except Exception:
            return False

    def validate_refresh_token(self, token: str) -> bool:
        try:
            decoded = decode_token(token)
            return decoded.get("type") == "refresh"
        except Exception:
            return False

    def get_uuid(self, token: str) -> uuid.UUID | None:
        try:
            decoded = decode_token(token)
            return uuid.UUID(decoded["sub"])
        except Exception:
            return None