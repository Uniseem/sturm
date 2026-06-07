import asyncio


async def process_with_deepseek_api(input_str: str, api_key: str) -> str:
    """
    强制通过 DeepSeek API 处理输入
    失败时抛出异常，绝不回退到原始输入
    """
    import aiohttp

    if not api_key or api_key.strip() == "":
        raise ValueError("未配置 DeepSeek API Key，请在代码中设置 api_key")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    prompt = f"""你是一个数学多项式专家。请分析以下输入，完成以下任务之一：

1. 如果输入是数学多项式表达式（如 "x^2-1"、"3x^3-2x+1" 等），将其转换为标准 Python/SymPy 格式
2. 如果输入是自然语言要求（如 "生成一个三次多项式"、"构造一个不可约多项式" 等），根据要求生成一个合适的多项式表达式

输入: {input_str}

转换/生成规则（必须遵守）：
1. 所有幂运算使用 ** 表示（如 x^3 转换为 x**3）
2. 所有乘法必须显式使用 *（如 2x 转换为 2*x）
3. 变量统一使用小写 x
4. 只返回转换/生成后的表达式字符串，不要任何解释、不要代码块标记
5. 如果无法理解输入或无法生成有效多项式，返回 "Invalid Polynomial"
6. 如果输入是自然语言要求，生成一个合适的多项式表达式，不要任何解释、不要代码块标记

正确输出示例：
输入: x^3 - 2x^2 + 3x - 4
输出: x**3 - 2*x**2 + 3*x - 4

输入: 3x^4-5x+2
输出: 3*x**4 - 5*x + 2

输入: 生成一个四次不可约多项式
输出: x**4 + x + 1

输入: x^2 - 1
输出: x**2 - 1

现在处理: {input_str}"""

    data = {
        "model": "deepseek-v4-flash",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.0,
        "max_tokens": 200,
        "thinking": {"type": "disabled"},
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers=headers,
                json=data,
                timeout=aiohttp.ClientTimeout(total=30),
            ) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise RuntimeError(f"API 请求失败 (状态码 {response.status}): {error_text}")

                result = await response.json()
                if "choices" not in result or len(result["choices"]) == 0:
                    raise RuntimeError("API 返回格式错误：无 choices 字段")

                processed = result["choices"][0]["message"]["content"].strip()
                processed = processed.replace("```python", "").replace("```", "").strip()

                if not processed:
                    raise RuntimeError("API 返回空字符串")
                if processed == "Invalid Polynomial":
                    raise RuntimeError("API 无法理解输入或无法生成有效多项式")
                if "x" not in processed.lower():
                    raise RuntimeError(f"API 返回无效表达式（不含变量x）: {processed}")

                return processed

    except asyncio.TimeoutError:
        raise RuntimeError("API 请求超时（30秒）")
    except Exception as e:
        if isinstance(e, RuntimeError):
            raise
        raise RuntimeError(f"API 调用异常: {str(e)}")

