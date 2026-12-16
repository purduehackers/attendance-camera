from __future__ import annotations

import ipaddress
import os
from pathlib import Path
import tomllib
from typing import Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Calibration(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    x_min: float = Field(0.1, ge=0, le=1)
    y_min: float = Field(0.1, ge=0, le=1)
    x_max: float = Field(0.9, ge=0, le=1)
    y_max: float = Field(0.9, ge=0, le=1)
    axis: Literal["x", "y"] = "y"
    position: float = Field(0.5, ge=0.1, le=0.9)
    inside: Literal["positive", "negative"] = "positive"
    deadband: float = Field(0.04, ge=0.005, le=0.15)
    confirmation_frames: int = Field(2, ge=1, le=10)
    max_gap_seconds: float = Field(1.5, ge=0.2, le=5)

    @model_validator(mode="after")
    def valid_geometry(self):
        if self.x_max - self.x_min < 0.1 or self.y_max - self.y_min < 0.1:
            raise ValueError("The counting region must span at least 10% of each image dimension.")
        if self.deadband >= min(self.position, 1 - self.position):
            raise ValueError("The deadband must leave room on both sides of the counting line.")
        return self


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    host: str = "127.0.0.1"
    port: int = Field(8000, ge=1, le=65535)
    camera_url: str = Field("", repr=False)
    database: Path = Path("local/attendance.sqlite3")
    model_path: Path = Path("local/models/yolox_tiny.onnx")
    detector: Literal["yolox_person", "head_ensemble", "head"] = "yolox_person"
    head_secondary_model_path: Path | None = None
    head_input_size: int = Field(640, ge=192, le=1280, multiple_of=32)
    head_input_height: int | None = Field(None, ge=128, le=1280, multiple_of=32)
    head_vga_fast: bool = False
    head_image_scale: float = Field(0.65, ge=0.25, le=1)
    head_min_width: float = Field(0.12, ge=0, le=0.5)
    head_min_height: float = Field(0.12, ge=0, le=0.5)
    token: str = Field("", repr=False)
    allowed_hosts: list[str] = Field(default_factory=lambda: ["localhost", "127.0.0.1", "[::1]"])
    demo: bool = False
    fps: float = Field(6, ge=2, le=90)
    confidence: float = Field(0.4, ge=0.15, le=0.9)
    inference_jobs: int = Field(1, ge=1, le=6)
    inference_threads: int = Field(3, ge=1, le=32)
    inference_pin_threads: bool = False
    inference_fallback_jobs: Literal[0, 2, 3, 4, 5, 6] = 0
    calibration: Calibration = Field(default_factory=Calibration)

    @model_validator(mode="after")
    def validate_network(self):
        if self.inference_fallback_jobs and (
            self.inference_jobs != 1 or self.inference_threads < self.inference_fallback_jobs
            or self.detector != "head" or self.fps < 30
        ):
            raise ValueError(
                "inference_fallback_jobs requires one head job at >=30 fps "
                "with at least as many threads as fallback jobs."
            )
        if self.head_vga_fast and (self.detector != "head" or self.head_image_scale != 1):
            raise ValueError("head_vga_fast requires the single-pass head detector at full scale.")
        if self.detector == "head_ensemble" and self.head_secondary_model_path is None:
            raise ValueError("head_ensemble requires head_secondary_model_path.")
        address = ipaddress.ip_address(self.host)
        if not address.is_loopback and len(self.token) < 24:
            raise ValueError(
                "A non-loopback listener requires ATTENDANCE_TOKEN of at least 24 characters."
            )
        if self.camera_url:
            source = urlsplit(self.camera_url)
            local_bridge = (
                source.scheme == "http"
                and source.hostname in ("127.0.0.1", "::1")
                and source.path == "/cam.ts"
                and not source.query
                and not source.username
                and not source.password
            )
            if not source.hostname or (source.scheme not in ("rtsp", "rtsps") and not local_bridge):
                raise ValueError("camera_url must be RTSP or a loopback HTTP /cam.ts bridge URL.")
        return self


def load_settings(path: Path | None, demo: bool = False) -> Settings:
    values = tomllib.loads(path.read_text()) if path else {}
    for env, key in (
        ("ATTENDANCE_TOKEN", "token"),
        ("ATTENDANCE_CAMERA_URL", "camera_url"),
        ("ATTENDANCE_HOST", "host"),
    ):
        if env in os.environ:
            values[key] = os.environ[env]
    if demo:
        values.update(demo=True, database="local/demo.sqlite3")
    return Settings.model_validate(values)
