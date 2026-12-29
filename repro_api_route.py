#!/usr/bin/env python3
"""Reproduce ARTEX's missed FastAPI @app.api_route decorator.

Run from the root of an ARTEX checkout:
    python repro_api_route.py
"""
import importlib.util
import json
import pathlib
import tempfile

module_path = pathlib.Path(
    "skills/greybox-source/scripts/extract_source_surface.py"
)
if not module_path.is_file():
    raise SystemExit(
        "Run this script from the root of an ARTEX checkout "
        "(could not find " + str(module_path) + ")"
    )

spec = importlib.util.spec_from_file_location("artex_source_surface", module_path)
surface = importlib.util.module_from_spec(spec)
spec.loader.exec_module(surface)

with tempfile.TemporaryDirectory() as repo:
    fixture = pathlib.Path(repo) / "routes.py"
    fixture.write_text(
        'from fastapi import FastAPI\n'
        'app = FastAPI()\n\n'
        '@app.get("/health")\n'
        'async def health():\n'
        '    return {"ok": True}\n\n'
        '@app.api_route("/admin/export/{record_id}", methods=["GET", "POST"])\n'
        'async def export_record(record_id: int):\n'
        '    return {"record_id": record_id}\n',
        encoding="utf-8",
    )

    result = surface.extract_dir(repo)
    routes = result["routes"]
    print("Routes ARTEX detected:")
    print(json.dumps(routes, indent=2))

    detected_paths = {route["path"] for route in routes}
    assert "/health" in detected_paths, "Control route was not detected"
    assert "/admin/export/{record_id}" in detected_paths, (
        "REPRODUCED: ARTEX silently omitted the FastAPI "
        "@app.api_route endpoint."
    )
