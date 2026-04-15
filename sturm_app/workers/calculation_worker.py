import asyncio
from PySide6.QtCore import QObject, Signal, Slot

from sturm_app.core.math_logic import (
    check_irreducibility_strict,
    find_roots_sturm,
    get_left_bound,
    get_right_bound,
)
from sturm_app.core.polynomial_parser import parse_polynomial
from sturm_app.services.deepseek_client import process_with_deepseek_api


class CalculationWorker(QObject):
    finished = Signal(object)
    error = Signal(str)

    @Slot(str, str)
    def process(self, input_text: str, api_key: str):
        left = None
        right = None

        try:
            try:
                processed = asyncio.run(process_with_deepseek_api(input_text, api_key))
            except Exception as api_error:
                self.error.emit(
                    f"DeepSeek API 错误: {str(api_error)}\n\n请检查：\n1. API Key 是否正确\n2. 网络连接\n3. 输入是否为合法数学表达式"
                )
                return

            try:
                poly = parse_polynomial(processed)
            except Exception as parse_error:
                self.error.emit(f"解析错误: {str(parse_error)}\n\nAPI 返回内容: {processed}")
                return

            try:
                left = get_left_bound(poly)
                right = get_right_bound(poly)
                roots = find_roots_sturm(poly, left, right)
                irreducibility = check_irreducibility_strict(poly)
            except Exception as math_error:
                self.error.emit(
                    f"数学计算错误: {str(math_error)}\n\n多项式: {poly}\n左边界: {left}\n右边界: {right}"
                )
                return

            self.finished.emit(
                {
                    "poly": poly,
                    "expr": str(poly.as_expr()),
                    "processed_str": processed,
                    "irreducibility": irreducibility,
                    "left_bound": left,
                    "right_bound": right,
                    "roots": roots,
                }
            )

        except Exception as e:
            import traceback

            self.error.emit(f"未预期错误: {str(e)}\n{traceback.format_exc()}")

