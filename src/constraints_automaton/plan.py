from pydantic import BaseModel
from typing import Literal
import json
from src.models.function_definitions_val import (
    FunctionCorrectnessChecker)


class Segment(BaseModel):
    """

    Attributes:
        name:
        type:
        closing_after_value:
    """
    name: str
    type: Literal["number", "integer", "string", "boolean"]
    closing_after_value: str


class Plan(BaseModel):
    """

    Attributes:
        name:
        text_after_name:
        segments_list:
    """
    name: str
    text_after_name: str
    segments_list: list[Segment]


def return_key_for_param(param_name: str,
                         param_type: Literal["number", "integer",
                                             "string",
                                             "boolean"]) -> str:
    key = json.dumps(param_name) + ": "
    if param_type == "string":
        return key + '"'
    return key


def build_plan_for_one_def(function: FunctionCorrectnessChecker) -> Plan:
    parameters_list = list(function.parameters)
    segments = []
    if len(parameters_list) == 0:
        return Plan(name=function.name,
                    text_after_name='", "parameters": {}}',
                    segments_list=[])
    for position, name in enumerate(parameters_list):
        param_name = name
        param_type = function.parameters[name].type
        is_last = (position == len(parameters_list) - 1)
        if is_last:
            param_ending = "}}"
        else:
            next_name = parameters_list[position+1]
            ending = return_key_for_param(next_name,
                                          function.parameters
                                          [next_name].type)
            param_ending = ", " + ending
        if param_type == "string":
            param_ending = '"' + param_ending
        segments.append(Segment(name=param_name, type=param_type,
                                closing_after_value=param_ending))
    first_ending = return_key_for_param(parameters_list[0],
                                        function.parameters
                                        [parameters_list[0]].type)
    return Plan(name=function.name,
                text_after_name='", "parameters": {' + first_ending,
                segments_list=segments)


def build_plans_dict(functions: list[FunctionCorrectnessChecker
                                     ]) -> dict[str, Plan]:
    func_dict: dict[str, Plan] = dict()
    for function in functions:
        func_key = function.name
        func_value = build_plan_for_one_def(function)
        func_dict[func_key] = func_value
    return func_dict
