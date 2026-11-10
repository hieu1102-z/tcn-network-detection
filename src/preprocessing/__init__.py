"""Dataset adapters and shared preprocessing infrastructure."""

from . import cicddos2019, cicids2017
from .common import DatasetSpec
from .pipeline import Preprocessor, iter_processed_batches, run

__all__ = ["DatasetSpec", "Preprocessor", "get_dataset", "iter_processed_batches", "run"]


def get_dataset(name: str) -> DatasetSpec:
    specs = {"cicddos2019": cicddos2019.SPEC, "cicids2017": cicids2017.SPEC}
    try:
        return specs[name]
    except KeyError as exc:
        raise ValueError(f"Unsupported dataset: {name}") from exc
