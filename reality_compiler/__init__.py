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
from reality_compiler.governance.health import (
    Invariant,
    LivingSystemBrief,
    SystemScanResult,
    Tension,
    create_default_brief,
)
from reality_compiler.graph import GraphEdge, GraphNode, GraphStore
from reality_compiler.kernel import SymbolGraph, TripleGraph, WolfLambLoop, XiKernel
from reality_compiler.operators import (
    AlgebraicKernel,
    AntiIdempotentNegation,
    CollapsePipeline,
    MöbiusOperator,
    ObserverFixpoint,
    PrimeAttractorField,
    TorsionFieldOperator,
    UniverseRuntimeOperator,
)
from reality_compiler.phases import (
    PHASE_REGISTRY,
    PhaseOrchestrator,
    PhaseProfile,
    PipelinePhase,
    get_phase_profile,
    list_phase_profiles,
    register_phase_profile,
    run_phase_pipeline,
)
from reality_compiler.plugins import (
    AlgebraPlugin,
    AlgebraPluginRegistry,
    IdentityAlgebraPlugin,
)
from reality_compiler.providers import LLMProvider, ProviderConfig, ProviderRegistry
from reality_compiler.reactive import (
    ReactiveStore,
    ReactiveValue,
    create_default_stores,
    define_store,
    get_store_registry,
    resolve_value,
    use_store,
)
from reality_compiler.reasoning import PLNFrontend, Space, Term, VectorSpace, VectorStore
from reality_compiler.registry import ConceptRegistry, create_default_registry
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
from reality_compiler.server import MCPToolRegistry, ToolDefinition, create_default_tool_registry
from reality_compiler.state import AsyncStateStore, SQLiteStateStore
from reality_compiler.trace_export import export_trace, export_trace_json, export_trace_jsonl
from reality_compiler.types import FieldArray, JSONDict, JSONValue

__version__ = "0.3.0"
__all__ = [
    # Core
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
    "AsyncStateStore",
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
    # Phases
    "PipelinePhase",
    "PhaseProfile",
    "PHASE_REGISTRY",
    "get_phase_profile",
    "list_phase_profiles",
    "register_phase_profile",
    "PhaseOrchestrator",
    "run_phase_pipeline",
    # Registry
    "ConceptRegistry",
    "create_default_registry",
    # Graph
    "GraphStore",
    "GraphNode",
    "GraphEdge",
    # Server
    "MCPToolRegistry",
    "ToolDefinition",
    "create_default_tool_registry",
    # Governance
    "ConstitutionalRule",
    "GovernanceFramework",
    "get_default_framework",
    "CapabilityGapRegistry",
    "GapRecord",
    "get_gap_registry",
    # Reactive State
    "ReactiveStore",
    "ReactiveValue",
    "define_store",
    "create_default_stores",
    "get_store_registry",
    "resolve_value",
    "use_store",
    # Collapse Operators
    "AlgebraicKernel",
    "AntiIdempotentNegation",
    "MöbiusOperator",
    "TorsionFieldOperator",
    "ObserverFixpoint",
    "UniverseRuntimeOperator",
    "PrimeAttractorField",
    "CollapsePipeline",
    # Kernel
    "XiKernel",
    "SymbolGraph",
    "TripleGraph",
    "WolfLambLoop",
    # Reasoning
    "Space",
    "Term",
    "PLNFrontend",
    "VectorSpace",
    "VectorStore",
    # Providers
    "LLMProvider",
    "ProviderConfig",
    "ProviderRegistry",
    # System Health
    "LivingSystemBrief",
    "Invariant",
    "Tension",
    "SystemScanResult",
    "create_default_brief",
]
