from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    llm_provider: str = "anthropic"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    llm_base_url: str = ""
    llm_model: str = ""

    model_config = {"env_file": "../.env", "extra": "ignore"}


settings = Settings()

