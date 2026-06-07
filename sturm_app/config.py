from dataclasses import dataclass
import os


@dataclass(frozen=True)
class AppConfig:
    api_key: str
    docs_url: str = (
        "https://taten.cn-nb1.rains3.com/sturm%E6%B1%82%E6%A0%B9%E8%BD%AF%E4%BB%B6%E8%AF%B4%E6%98%8E%E4%B9%A6.pdf"
    )


def _load_api_key() -> str:
    try:
        from sturm_app import local_secrets

        key = getattr(local_secrets, "DEEPSEEK_API_KEY", "")
        if key and key.strip():
            return key.strip()
    except ImportError:
        pass

    return os.getenv("DEEPSEEK_API_KEY", "")


def load_config() -> AppConfig:
    return AppConfig(api_key=_load_api_key())

