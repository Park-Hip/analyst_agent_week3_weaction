from pydantic import BaseModel, Field
import re

from src.tools.base import BaseAgentTool

class CalculatorInput(BaseModel):
    expression: str = Field(description="Biểu thức toán học. Ví dụ: '1000000 * 0.015 * 30 / 365'")

class CalculatorTool(BaseAgentTool):
    name: str = "calculator_tool"
    description: str = """
        Tính toán biểu thức số học.
        Dùng khi: user hỏi tính, cộng, trừ, nhân, chia, lãi, tổng.
        KHÔNG dùng cho: phân tích văn bản, ngày tháng.
    """
    args_schema: type[BaseModel] = CalculatorInput

    def execute(self, expression: str) -> str:
        if not re.match(r'^[0-9\+\-\*\/\.\(\)\s]+$', expression):
            return "Error: Invalid characters in mathematical expression. Only numbers and basic operators allowed."

        try:
            result = eval(expression, {"__builtins__": None}, {})
            return str(round(result, 4))
        except Exception as e:
            return f"Error computing expression: {str(e)}"

calculator_tool = CalculatorTool()
