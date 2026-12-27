"""A save writes the same bytes as ``json.dump`` and encodes a vector once.

Every save writes every row. Before 1.3.1 each save also turned every
unchanged vector into decimal text again, so one deposit into a store of
1,600 records cost about a third of a second.
"""

from __future__ import annotations

import io
import json
import random
import time
from pathlib import Path
from uuid import UUID, uuid4

import pytest

import moneta.durability as dur_mod
from moneta.durability import DurabilityManager
from moneta.ecs import ECS
from moneta.types import EntityState


def _add(ecs: ECS, vector: list, payload: str = "note", entity_id: UUID | None = None) -> UUID:
    entity_id = entity_id or uuid4()
    ecs.add(
        entity_id=entity_id,
        payload=payload,
        embedding=vector,
        utility=1.0,
        protected_floor=0.0,
        state=EntityState.VOLATILE,
        now=123.25,
    )
    return entity_id


@pytest.fixture
def manager(tmp_path: Path) -> DurabilityManager:
    return DurabilityManager(tmp_path / "s.json", tmp_path / "s.wal")


def _saved(manager: DurabilityManager, ecs: ECS) -> str:
    """Save, and check the file against ``json.dump`` of the same rows."""
    manager.snapshot_ecs(ecs)
    text = manager._snapshot_path.read_bytes().decode("utf-8")
    head = json.loads(text)
    plain = io.StringIO()
    json.dump(
        {
            "snapshot_version": head["snapshot_version"],
            "snapshot_created_at": head["snapshot_created_at"],
            "rows": dur_mod._build_rows(ecs),
        },
        plain,
    )
    assert text == plain.getvalue()
    return text


def test_the_bytes_are_those_of_json_dump(manager: DurabilityManager) -> None:
    rng = random.Random(7)
    ecs = ECS()
    _saved(manager, ecs)
    _add(ecs, [rng.uniform(-1, 1) for _ in range(384)], 'quote " slash \\ line\n é 日本 \u2028')
    _add(ecs, [], "")
    _add(ecs, [0.0, -0.0, 1e-320, 1e300, float("inf"), float("nan"), 1 / 3])
    _add(ecs, [10**400, 1, 1.0])  # array('d') cannot hold it, so the ECS keeps the list
    for _ in range(3):
        _saved(manager, ecs)


@pytest.mark.parametrize("before, after", [([0.0, 1.0], [-0.0, 1.0]), ([0.5], [0.5, 0.5])])
def test_a_changed_vector_is_written_as_it_is_now(
    manager: DurabilityManager, before: list, after: list
) -> None:
    """The same id can come back with another vector (removed, then hydrated)."""
    ecs = ECS()
    entity_id = _add(ecs, before)
    _saved(manager, ecs)
    ecs.remove(entity_id)
    _add(ecs, after, entity_id=entity_id)
    row = json.loads(_saved(manager, ecs))["rows"][0]
    assert repr(row["semantic_vector"]) == repr(after)


def test_the_next_save_encodes_only_the_new_vector(
    manager: DurabilityManager, monkeypatch: pytest.MonkeyPatch
) -> None:
    ecs = ECS()
    ids = [_add(ecs, [i / 7, i / 11]) for i in range(20)]
    manager.snapshot_ecs(ecs)
    real, encoded = json.dumps, []

    def dumps(value, *args, **kwargs):
        if isinstance(value, list) and value and isinstance(value[0], float):
            encoded.append(value)
        return real(value, *args, **kwargs)

    monkeypatch.setattr(dur_mod.json, "dumps", dumps)
    ecs.remove(ids[3])
    _add(ecs, [0.25, 0.75])
    manager.snapshot_ecs(ecs)
    assert encoded == [[0.25, 0.75]]
    assert len(manager._vector_text) == 20 and str(ids[3]) not in manager._vector_text


@pytest.mark.load
def test_a_save_after_the_first_is_at_least_three_times_as_fast(
    manager: DurabilityManager,
) -> None:
    rng = random.Random(7)
    ecs = ECS()
    for _ in range(1500):
        _add(ecs, [rng.uniform(-1, 1) for _ in range(384)], "x" * 300)

    def seconds(work) -> float:
        times = []
        for _ in range(3):
            start = time.perf_counter()
            work()
            times.append(time.perf_counter() - start)
        return min(times)

    rows = dur_mod._build_rows(ecs)
    plain = seconds(lambda: json.dump({"rows": rows}, io.StringIO()))
    manager.snapshot_ecs(ecs)
    assert seconds(lambda: manager._encode_snapshot({"rows": rows}, io.StringIO())) < plain / 3
