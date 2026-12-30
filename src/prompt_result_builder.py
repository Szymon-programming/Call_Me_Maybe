import json
from src.models import (OutputChecker,
                        FunctionCorrectnessChecker)
from src.constraints_automaton import Plan


def build_prompt(functions: list[FunctionCorrectnessChecker],
                 request: str) -> str:
    text = ("Choose the function that answers the request "
            "and extract its arguments.\nFunctions:\n")
    for function in functions:
        parts = [f"{name}: {parameter.type}"
                 for name, parameter in function.parameters.items()]
        part = ", ".join(parts)
        text += f"- {function.name}({part}): {function.description}\n"
    text += f"Request: {request}\nAnswer: "
    return text


def build_result(prompt: str, answer: str,
                 plans: dict[str, Plan]) -> OutputChecker:
    text_to_dict = json.loads(answer)
    param = text_to_dict["parameters"]
    plan = plans[text_to_dict["name"]]
    for part in plan.segments_list:
        if part.type == "number":
            param[part.name] = float(param[part.name])
    return OutputChecker(prompt=prompt, name=plan.name,
                         parameters=param)
