from pydantic import BaseModel, Field, field_validator


class UserAuth(BaseModel):
    username: str = Field(min_length=1, max_length=32, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=5, max_length=72)

    @field_validator("password")
    @classmethod
    def password_must_not_be_spaces(cls, password: str) -> str:
        if any(char.isspace() for char in password):
            raise ValueError("Пароль не должен содержать пробелы или переносы строк")
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Слишком длинный пароль")
        return password
