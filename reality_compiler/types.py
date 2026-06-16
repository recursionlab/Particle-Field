from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Any, Dict, Union, Iterator
import numpy as np
import numpy.typing as npt

JSONValue = Union[str, int, float, bool, None, Dict[str, Any], List[Any]]
JSONDict = Dict[str, Any]

# Common type aliases for cross-module use
FieldArray = npt.NDArray[np.float64]

# Re-export TorsionTensor for cross-module imports
from reality_compiler.field.torsion import TorsionTensor

__all__ = [
    "JSONValue",
    "JSONDict",
    "FieldArray",
    "WordSense",
    "MScript",
    "RealityAxis",
    "TorsionTensor",
]

class WordSense(BaseModel):
    """Represent unified syntax/semantics objects as foundational 'amino acid' sequences."""
    token: str
    operator_label: Optional[str] = Field(None, description="Symbolic operator label (e.g., Ξ, τ, Ω)")
    functional_logic: Optional[str] = Field(None, description="Underlying functional logic (e.g., RECURSIVE_FOLD)")
    semantic_weight: float = Field(1.0, ge=0.0, description="Weight of this WordSense in field calculations")

class MScript(BaseModel):
    """Polypeptide sequence of symbolic operators."""
    model_config = ConfigDict(arbitrary_types_allowed=True)

    sequences: List[WordSense] = Field(default_factory=list, description="Ordered sequence of WordSense objects")

    def __len__(self) -> int:
        return len(self.sequences)

    def __getitem__(self, index: int) -> WordSense:
        return self.sequences[index]

class RealityAxis(BaseModel):
    """FEP+ Reality Axis coordinates."""
    obj_subj: float = Field(0.0, description="Objective-Subjective axis")
    priv_pub: float = Field(0.0, description="Private-Public axis")
    var_inv: float = Field(0.0, description="Variational-Invariant axis")
    pres_ext: float = Field(0.0, description="Present-Extended axis")

    @classmethod
    def zero(cls) -> "RealityAxis":
        """Return a zero-initialized RealityAxis for strict constructor contexts."""
        return cls(obj_subj=0.0, priv_pub=0.0, var_inv=0.0, pres_ext=0.0)