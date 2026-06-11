from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class VariableSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    required: bool = False
    default: Any = None


class ArtifactConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: Literal["mdc"] = "mdc"
    target: str | None = None


class PromptConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1)
    version: str = Field(min_length=1)
    description: str | None = None
    variables: dict[str, VariableSpec] = Field(default_factory=dict)
    runtime: dict[str, Any] = Field(default_factory=dict)
    artifact: ArtifactConfig = Field(default_factory=ArtifactConfig)

    def template_context(self) -> dict[str, Any]:
        return {
            name: variable.default
            for name, variable in self.variables.items()
            if variable.default is not None
        }


class CompileOptions(BaseModel):
    optimize: bool = False
    inspect: bool = False
    dryrun: bool = False


class CompileResult(BaseModel):
    status: Literal["ok", "error"]
    tool_name: Literal["prompt-compiler"] = "prompt-compiler"
    tool_version: str
    input_path: str
    output_path: str
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    error: dict[str, str] | None = None
