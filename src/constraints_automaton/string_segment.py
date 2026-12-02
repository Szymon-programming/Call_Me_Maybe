from enum import Enum

class TextState(Enum):
    NORMAL = "normal",
    ESCAPE = "escape"


def is_sign_allowed(state: TextState,
                    text: str) -> TextState | None:
    for sign in text:
        #tu logika stanu
    
