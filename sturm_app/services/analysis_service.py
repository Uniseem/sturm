from __future__ import annotations

from typing import Any, Dict, List

import numpy as np
from sympy import latex

from sturm_app.core.math_logic import (
    check_irreducibility_strict,
    find_roots_sturm,
    get_left_bound,
    get_right_bound,
)
from sturm_app.core.polynomial_parser import parse_polynomial
from sturm_app.services.deepseek_client import process_with_deepseek_api


async def analyze_input(input_text: str, api_key: str) -> Dict[str, Any]:
    processed = await process_with_deepseek_api(input_text, api_key)
    poly = parse_polynomial(processed)

    left = float(get_left_bound(poly))
    right = float(get_right_bound(poly))
    roots: List[float] = find_roots_sturm(poly, left, right)
    irreducibility = check_irreducibility_strict(poly)

    x_vals = np.linspace(left, right, 240)
    y_vals = [float(poly.eval(float(x))) for x in x_vals]

    return {
        "expr": str(poly.as_expr()),
        "processed_str": processed,
        "latex": latex(poly.as_expr()),
        "irreducibility": irreducibility,
        "left_bound": left,
        "right_bound": right,
        "roots": roots,
        "plot": {
            "x": [float(x) for x in x_vals],
            "y": y_vals,
        },
    }
