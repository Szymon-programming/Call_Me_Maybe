from pydantic import RootModel, NonNegativeInt, model_validator
from collections import Counter


class ModelDictionaryChecker(RootModel[dict[str, NonNegativeInt]]):
    """Pydantic model validating content of vocab.json file.

    Class validates whether vocab file is a
    text to non negative integer dictionary.

    Attributes:
        root: Mapping token text to its ID.
    """

    @model_validator(mode='after')
    def check_if_unique_ids(self) -> "ModelDictionaryChecker":
        """Check whether there are no ID duplicates.

        This function validates whether there are
        no duplicates in loaded model dictionary IDs.

        Returns:
            The validated model instance.

        Raises:
            ValueError: If any ID appears more than once.
        """
        duplicates = [name for name, count in
                      Counter(self.root.values()).items() if count > 1]
        if len(duplicates) > 0:
            raise ValueError(f"duplicated IDs: {duplicates[:5]}")
        return self
