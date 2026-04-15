from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    docs_url: str = (
        "https://taten.cn-nb1.rains3.com/sturm%E6%B1%82%E6%A0%B9%E8%BD%AF%E4%BB%B6%E8%AF%B4%E6%98%8E%E4%B9%A6.pdf"
    )


def load_config() -> AppConfig:
    # Security: only read API key from environment variable.
    return AppConfig(api_key=os.getenv("DEEPSEEK_API_KEY", ""))

