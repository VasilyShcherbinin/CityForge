"""Public document types. Use Document.read or parse at file boundaries."""

from .assets import AssetManifest, BuildingModel, MeshArrays, ModelBundle
from .inputs import BuildingSpec, CameraSet, FixtureFacts
from .reports import (
    Attempt,
    BuildRecord,
    CompileReport,
    CompileRequest,
    Release,
    RenderReport,
    VerifyReport,
)

DOCUMENTS = (
    BuildingSpec,
    FixtureFacts,
    CameraSet,
    BuildingModel,
    AssetManifest,
    Attempt,
    BuildRecord,
    CompileReport,
    VerifyReport,
    RenderReport,
    Release,
)
__all__ = [
    "DOCUMENTS",
    "AssetManifest",
    "Attempt",
    "BuildRecord",
    "BuildingModel",
    "BuildingSpec",
    "CameraSet",
    "CompileReport",
    "CompileRequest",
    "FixtureFacts",
    "MeshArrays",
    "ModelBundle",
    "Release",
    "RenderReport",
    "VerifyReport",
]
