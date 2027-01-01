"""Bridge Revup stage classes into the AI Engine registry (optional colocated deploy)."""

from __future__ import annotations

import os
import sys
from typing import List

from loguru import logger

from .registry import register_stage


def register_telco_revup_stages() -> List[str]:
    """Register stages from nexus-telco-revup when TELCO_REVUP_BACKEND_ROOT is set."""
    root = (os.getenv("TELCO_REVUP_BACKEND_ROOT") or "").strip()
    if not root:
        logger.warning("TELCO_REVUP_BACKEND_ROOT unset; skipping telco-revup stage import")
        return []

    if root not in sys.path:
        sys.path.insert(0, root)

    try:
        from src.stages import STAGE_REGISTRY as revup_registry
    except Exception as exc:
        logger.exception("Failed to import Revup stage registry: {}", exc)
        return []

    registered: List[str] = []
    for stage_id, stage_class in revup_registry.items():
        try:
            register_stage(stage_id, stage_class)
            registered.append(stage_id)
        except Exception as exc:
            logger.warning("Could not register Revup stage {}: {}", stage_id, exc)
    logger.info("Registered {} telco-revup stages in AI Engine worker", len(registered))
    return registered