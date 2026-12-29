"""Wire primitives and canonical document boundary."""

import hashlib
import json
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

JSON_LIMIT = 4 * 1024**2
BINARY_LIMIT = 64 * 1024**2
Id = Annotated[str, Field(pattern=r"^[A-Za-z0-9_-]+$")]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
NormalizeZero = AfterValidator(lambda x: x or 0.0)
Real = Annotated[float, NormalizeZero]
Positive = Annotated[float, Field(gt=0), NormalizeZero]
Nonnegative = Annotated[float, Field(ge=0), NormalizeZero]
Index = Annotated[int, Field(ge=0)]
Count = Annotated[int, Field(gt=0)]
Vec2 = tuple[Real, Real]
Vec3 = tuple[Real, Real, Real]
Row = tuple[Real, Real, Real, Real]
Mat4 = tuple[Row, Row, Row, Row]
IDENTITY = (
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 1.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, 0.0),
    (0.0, 0.0, 0.0, 1.0),
)
AXIS = (IDENTITY[0], IDENTITY[2], (0.0, -1.0, 0.0, 0.0), IDENTITY[3])
Severity = Literal["error", "warning"]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique(values):
    values = tuple(values)
    require(len(values) == len(set(values)), "duplicate identifier")
    return tuple(sorted(values))


def by_id(records):
    unique(x.id for x in records)
    return tuple(sorted(records, key=lambda x: x.id))


type Records[T] = Annotated[tuple[T, ...], AfterValidator(by_id)]


class Record(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        frozen=True,
        allow_inf_nan=False,
        revalidate_instances="always",
    )


def object_pairs(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "duplicate JSON key")
    return result


class Document(Record):
    schema_version: Literal["1.0"]

    @classmethod
    def parse(cls, raw: bytes):
        require(len(raw) <= JSON_LIMIT, "oversized JSON")
        json.loads(raw.decode("utf-8"), object_pairs_hook=object_pairs)
        return cls.model_validate_json(raw)

    @classmethod
    def read(cls, path):
        with path.open("rb") as stream:
            return cls.parse(stream.read(JSON_LIMIT + 1))

    def canonical(self):
        raw = json.dumps(
            self.model_dump(mode="json"),
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
            separators=(",", ":"),
        ).encode()
        require(len(raw) <= JSON_LIMIT, "oversized JSON")
        return raw

    def digest(self):
        return hashlib.sha256(self.canonical()).hexdigest()


class Box(Record):
    min: Vec3
    max: Vec3

    @model_validator(mode="after")
    def bounds(self):
        require(all(a < b for a, b in zip(self.min, self.max)), "empty box")
        return self
