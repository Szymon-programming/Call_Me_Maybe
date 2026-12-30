import numpy as np
from typing import Any
from pydantic import BaseModel, ConfigDict
import src.constraints_automaton as ca


class Session(BaseModel):
    def add_forced(self, text: str) -> None:
        raise NotImplementedError

    def choose(self, mask: np.ndarray) -> int:
        raise NotImplementedError


class RandomSession(Session):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    rng: np.random.Generator

    def add_forced(self, text: str) -> None:
        pass

    def choose(self, mask: np.ndarray) -> int:
        rng_list = self.rng.normal(size=len(mask)).tolist()
        return ca.choose_best_token(rng_list, mask)


class ModelSession(Session):
    model: Any
    ids: list[int] = []

    def add_forced(self, text: str) -> None:
        numbers = self.model.encode(text)[0].tolist()
        self.ids.extend(numbers)

    def choose(self, mask: np.ndarray) -> int:
        grades_list = self.model.get_logits_from_input_ids(self.ids)
        token_num = ca.choose_best_token(grades_list, mask)
        self.ids.append(token_num)
        return token_num


class ToolBox(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    plans: dict[str, ca.Plan]
    text_to_id: dict[str, int]
    id_to_text: list[str | None]
    normal_mask: np.ndarray
    escape_mask: np.ndarray
    quote_tokens: list[tuple[int, str, str]]
    escape_ids: list[int]
    number_candidates: list[str]
    integer_candidates: list[str]


def generate_name(session: Session, plans: dict[str, ca.Plan],
                  text_to_id: dict[str, int],
                  id_to_text: list[str | None]) -> str:
    typed = ""
    names_list = list(plans.keys())
    while True:
        after_name = ""
        if typed in plans:
            after_name = plans[typed].text_after_name
        numbers, end_numbers = ca.choose_allowed_names_and_end(
            typed, names_list, text_to_id, after_name)
        if not numbers:
            session.add_forced(after_name)
            return typed
        mask = ca.mask_from_ids(numbers | end_numbers, len(id_to_text))
        token_num = session.choose(mask)
        text = id_to_text[token_num]
        if text is None:
            raise ca.TokenException("Token has no text")
        if token_num in end_numbers:
            session.add_forced(after_name[len(text):])
            return typed
        typed += text


def generate_number(session: Session, closing: str,
                    text_to_id: dict[str, int],
                    id_to_text: list[str | None],
                    candidates: list[str]) -> str:
    typed = ""
    while True:
        numbers = ca.allowed_number_tokens(typed, closing,
                                           text_to_id, candidates)
        mask = ca.mask_from_ids(numbers, len(id_to_text))
        token_num = session.choose(mask)
        text = id_to_text[token_num]
        if text is None:
            raise ca.TokenException("Token has no text")
        if closing.startswith(text):
            session.add_forced(closing[len(text):])
            return typed
        typed += text


def generate_boolean(session: Session, closing: str,
                     text_to_id: dict[str, int],
                     id_to_text: list[str | None]) -> str:
    typed = ""
    while True:
        numbers = ca.choose_allowed_bool_tokens(typed, text_to_id)
        if not numbers:
            session.add_forced(closing)
            return typed
        mask = ca.mask_from_ids(numbers, len(id_to_text))
        token_num = session.choose(mask)
        text = id_to_text[token_num]
        if text is None:
            raise ca.TokenException("Token has no text")
        typed += text


def generate_string(session: Session, closing: str,
                    id_to_text: list[str | None],
                    normal_mask: np.ndarray, escape_mask: np.ndarray,
                    quote_tokens: list[tuple[int, str, str]],
                    escape_ids: list[int],
                    max_tokens: int = 30) -> str:
    typed = ""
    state = ca.TextState.NORMAL
    count = 0
    closing_dict = ca.find_closing_tokens(closing, quote_tokens)
    while True:
        mask = ca.return_allowed_mask(state, normal_mask, escape_mask,
                                      closing_dict, count, max_tokens,
                                      escape_ids)
        token_num = session.choose(mask)
        text = id_to_text[token_num]
        if text is None:
            raise ca.TokenException("Token has no text")
        count += 1
        state, typed, rest = ca.move_string_by_token(state, typed,
                                                     token_num, text,
                                                     closing_dict)
        if rest is not None:
            session.add_forced(rest)
            return typed


def build_toolbox(plans: dict[str, ca.Plan], text_to_id: dict[str, int],
                  id_to_text: list[str | None]) -> ToolBox:
    normal_mask, escape_mask = ca.build_string_masks(id_to_text)
    quote_tokens = ca.build_quote_tokens(id_to_text)
    escape_ids = ca.return_escape_ids(text_to_id)
    number_candidates = ca.tokens_with_chars(id_to_text, "0123456789-.")
    integer_candidates = ca.tokens_with_chars(id_to_text, "0123456789-")
    return ToolBox(plans=plans, text_to_id=text_to_id, id_to_text=id_to_text,
                   normal_mask=normal_mask, escape_mask=escape_mask,
                   quote_tokens=quote_tokens, escape_ids=escape_ids,
                   number_candidates=number_candidates,
                   integer_candidates=integer_candidates)


def generate_answer(session: Session, toolbox: ToolBox) -> str:
    answer = '{"name": "'
    session.add_forced(answer)
    name = generate_name(session, toolbox.plans, toolbox.text_to_id,
                         toolbox.id_to_text)
    name_plan = toolbox.plans[name]
    answer += name + name_plan.text_after_name
    for segment in name_plan.segments_list:
        if segment.type == "string":
            answer += generate_string(session, segment.closing_after_value,
                                      toolbox.id_to_text, toolbox.normal_mask,
                                      toolbox.escape_mask,
                                      toolbox.quote_tokens,
                                      toolbox.escape_ids)
        elif segment.type == "boolean":
            answer += generate_boolean(session, segment.closing_after_value,
                                       toolbox.text_to_id, toolbox.id_to_text)
        elif segment.type == "integer":
            answer += generate_number(session, segment.closing_after_value,
                                      toolbox.text_to_id, toolbox.id_to_text,
                                      toolbox.integer_candidates)
        elif segment.type == "number":
            answer += generate_number(session, segment.closing_after_value,
                                      toolbox.text_to_id, toolbox.id_to_text,
                                      toolbox.number_candidates)
        answer += segment.closing_after_value
    return answer
