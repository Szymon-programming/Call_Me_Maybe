from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from llm_sdk.llm_sdk import Small_LLM_Model


class ModelException(Exception):
    """Error raised when there are problems with llm model.

    The message is written for the user
    and is printed as it is.
    """


def load_model() -> "Small_LLM_Model":
    """Load the language model.

    The SDK is imported only here, because importing it takes a long
    time. Programs that fail earlier, for example on a wrong input
    file, do not have to wait for it.

    Returns:
        The loaded model, ready to return logits.

    Raises:
        ModelException: If the model cannot be loaded.
    """
    from llm_sdk.llm_sdk import Small_LLM_Model
    try:
        model = Small_LLM_Model()
    except Exception as e:
        raise ModelException(f"cannot load the model: {e}") from e
    return model
