"""
RealityCompiler - QRFT/MRCOS Reality Compilation Engine
"""

from reality_compiler.benchmarks import BenchmarkResult, benchmark_callable, benchmark_compile
from reality_compiler.checks import (
    AssociatorNormCheck,
    AssociatorReport,
    BianchiDefectMonitor,
    BianchiDefectReport,
    MaslovGapCheck,
    MaslovReport,
)
from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import GlitchonConfig, RealityCompilerConfig, get_32d_config
from reality_compiler.exceptions import (
    ConfigurationError,
    GlitchonError,
    QRFTError,
    RecursiveCollapse,
    TopologicalError,
)
from reality_compiler.plugins import (
    AlgebraPlugin,
    AlgebraPluginRegistry,
    IdentityAlgebraPlugin,
    create_default_registry,
)
from reality_compiler.safety import PromptSafetyGuard, SafetyFinding, SafetySeverity
from reality_compiler.schemas import (
    AeonicRefractionReport,
    CompileRequest,
    CompileResult,
    MetricSnapshot,
    RealityAxisSnapshot,
    SemanticPhoton,
    TraceEvent,
)
from reality_compiler.state import SQLiteStateStore
from reality_compiler.trace_export import export_trace, export_trace_json, export_trace_jsonl
from reality_compiler.types import FieldArray, JSONDict, JSONValue

__version__ = "0.3.0"
__all__ = [
    "RealityCompiler",
    "RealityCompilerConfig",
    "BenchmarkResult",
    "benchmark_compile",
    "benchmark_callable",
    "AssociatorNormCheck",
    "AssociatorReport",
    "BianchiDefectMonitor",
    "BianchiDefectReport",
    "MaslovGapCheck",
    "MaslovReport",
    "GlitchonConfig",
    "get_32d_config",
    "QRFTError",
    "RecursiveCollapse",
    "GlitchonError",
    "TopologicalError",
    "ConfigurationError",
    "CompileRequest",
    "CompileResult",
    "TraceEvent",
    "MetricSnapshot",
    "RealityAxisSnapshot",
    "SemanticPhoton",
    "AeonicRefractionReport",
    "SQLiteStateStore",
    "export_trace",
    "export_trace_json",
    "export_trace_jsonl",
    "PromptSafetyGuard",
    "SafetyFinding",
    "SafetySeverity",
    "AlgebraPlugin",
    "AlgebraPluginRegistry",
    "IdentityAlgebraPlugin",
    "create_default_registry",
    "JSONDict",
    "JSONValue",
    "FieldArray",
]
