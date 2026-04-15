import re
from typing import Optional

from sympy import Poly
from sympy.abc import x


def parse_polynomial(processed_str: str) -> Optional[Poly]:
    """
    解析经过 DeepSeek 处理后的多项式字符串
    使用 SymPy 确保精确性
    """
    try:
        s = processed_str.replace(" ", "")
        s = re.sub(r"(\d)([xX])", r"\1*\2", s)
        s = re.sub(r"([xX])(\d)", r"\1**\2", s)

        expr = eval(s, {"__builtins__": {}}, {"x": x, "X": x})
        poly = Poly(expr, x, domain="QQ")

        if poly.is_zero:
            raise ValueError("多项式不能为零")

        return poly

    except Exception as e:
        raise ValueError(f"无法解析多项式 '{processed_str}': {str(e)}")

