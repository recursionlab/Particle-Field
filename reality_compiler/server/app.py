"""
Local FastAPI Scaffolding - Route discovery and server bootstrap.
Based on TESTLAB Nitro route convention: server/routes/api/* → auto-discovered handlers.
"""

from __future__ import annotations

import importlib
import inspect
import logging
import pkgutil
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from fastapi import FastAPI

logger = logging.getLogger("reality_compiler.server.app")


class Route:
    """
    Decorator to register a handler with method + path.
    Mirrors Nitro's defineHandler() + file-based routing convention.

    Usage:
        @route("GET", "/health")
        async def health():
            return {"status": "ok"}
    """

    def __init__(self, method: str, path: str):
        self.method = method.upper()
        self.path = path

    def __call__(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        fn._route_method = self.method  # type: ignore[attr-defined]
        fn._route_path = self.path  # type: ignore[attr-defined]
        return fn


class RouteRegistry:
    """
    Auto-discovers and registers route handlers from route modules.
    Mirrors Nitro's file-based routing in server/routes/api/.
    """

    def __init__(self, route_package: str = "reality_compiler.server.routes"):
        self._handlers: list[dict[str, Any]] = []
        self._route_package = route_package

    def discover(self) -> list[dict[str, Any]]:
        """Scan route package for decorated handlers."""
        self._handlers.clear()
        try:
            pkg = importlib.import_module(self._route_package)
            pkg_path = Path(pkg.__file__).parent if pkg.__file__ else None
        except (ImportError, AttributeError):
            logger.info(f"Route package '{self._route_package}' not found, skipping discovery")
            return self._handlers

        if not pkg_path or not pkg_path.exists():
            return self._handlers

        for _importer, modname, is_pkg in pkgutil.iter_modules([str(pkg_path)]):
            if is_pkg or modname.startswith("_"):
                continue
            try:
                module = importlib.import_module(f"{self._route_package}.{modname}")
                for name, obj in inspect.getmembers(module):
                    if hasattr(obj, "_route_method") and hasattr(obj, "_route_path"):
                        self._handlers.append(
                            {
                                "name": name,
                                "method": obj._route_method,
                                "path": obj._route_path,
                                "handler": obj,
                                "module": modname,
                            }
                        )
                        logger.info(f"Discovered route: {obj._route_method} {obj._route_path}")
            except Exception as e:
                logger.warning(f"Failed to load route module '{modname}': {e}")

        return self._handlers

    def get_handlers(self) -> list[dict[str, Any]]:
        return self._handlers if self._handlers else self.discover()


class ServerConfig:
    """Server configuration. Mirrors TESTLAB vite.config.ts + nitro.config.ts params."""

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 8080,
        cors_origins: list[str] | None = None,
        debug: bool = False,
        title: str = "RealityCompiler API",
        version: str = "0.3.0",
    ):
        self.host = host
        self.port = port
        self.cors_origins = cors_origins or ["*"]
        self.debug = debug
        self.title = title
        self.version = version


def create_app(config: ServerConfig | None = None) -> FastAPI | None:
    """
    Create and configure a FastAPI application.
    Returns None if FastAPI is not installed (optional dependency).

    Mirrors TESTLAB's Vite+Nitro bootstrap pattern with CORS, routes, middleware.
    """
    config = config or ServerConfig()

    try:
        from fastapi import FastAPI
        from fastapi.middleware.cors import CORSMiddleware
    except ImportError:
        logger.warning("FastAPI not installed. Install with: pip install fastapi uvicorn")
        return None

    app = FastAPI(
        title=config.title,
        version=config.version,
        docs_url="/docs" if config.debug else None,
        redoc_url="/redoc" if config.debug else None,
    )

    # CORS middleware (mirrors Nitro's implicit CORS handling)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Discover and register routes
    registry = RouteRegistry()
    handlers = registry.discover()

    for h in handlers:
        method = h["method"]
        path = h["path"]
        handler_fn = h["handler"]

        # Register on the FastAPI app using the appropriate method
        if method == "GET":
            app.get(path)(handler_fn)
        elif method == "POST":
            app.post(path)(handler_fn)
        elif method == "PUT":
            app.put(path)(handler_fn)
        elif method == "DELETE":
            app.delete(path)(handler_fn)
        elif method in ("PATCH",):
            app.patch(path)(handler_fn)
        else:
            app.get(path)(handler_fn)

    # Health endpoint (always available)
    @app.get("/health")
    async def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "version": config.version,
            "service": config.title,
        }

    return app


def run_server(config: ServerConfig | None = None) -> None:
    """
    Run the FastAPI server. Mirrors TESTLAB's `npm run dev` with vite on port 8080.
    """
    config = config or ServerConfig()
    app = create_app(config)

    if app is None:
        logger.error(
            "Cannot start server. FastAPI is not installed. "
            "Install with: pip install fastapi uvicorn"
        )
        return

    try:
        import uvicorn

        logger.info(f"Starting server on {config.host}:{config.port}")
        uvicorn.run(
            app,
            host=config.host,
            port=config.port,
            log_level="debug" if config.debug else "info",
        )
    except ImportError:
        logger.error("uvicorn not installed. Install with: pip install uvicorn")
