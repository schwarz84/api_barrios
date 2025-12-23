# services/barrios_service.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import httpx
from shapely.geometry import shape, Point
from shapely.validation import make_valid

WFS_URL = (
    "https://geocloud.municipalidadsalta.gob.ar/geoserver/wfs"
    "?service=WFS&request=GetFeature"
    "&typeName=public:barrios_junio2025"
    "&outputFormat=application/json"
)

@dataclass(frozen=True)
class BarrioFeature:
    nombre: str
    props: dict[str, Any]
    geom: Any  # shapely geometry
    bbox: tuple[float, float, float, float]  # (minx, miny, maxx, maxy)

class BarriosService:
    def __init__(self, url: str = WFS_URL) -> None:
        self.url = url
        self._features: list[BarrioFeature] = []
        self._barrios: list[str] = []
        self._loaded: bool = False

    @property
    def loaded(self) -> bool:
        return self._loaded

    async def load(self) -> None:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(self.url, headers={"Accept": "application/json"})
            r.raise_for_status()
            data = r.json()

        feats = data.get("features", []) or []
        parsed: list[BarrioFeature] = []
        barrios_set = set()

        for f in feats:
            props = f.get("properties") or {}
            nombre = props.get("nombre_bar") or "SIN_NOMBRE"
            barrios_set.add(nombre)

            geom_dict = f.get("geometry")
            if not geom_dict:
                continue

            g = shape(geom_dict)
            if hasattr(g, "is_valid") and not g.is_valid:
                try:
                    g = make_valid(g)  # Shapely 2.x
                except Exception:
                    g = g.buffer(0)

            parsed.append(BarrioFeature(nombre=nombre, props=props, geom=g, bbox=g.bounds))

        self._features = parsed
        self._barrios = sorted(barrios_set)
        self._loaded = True

    def barrios(self) -> list[str]:
        return self._barrios

    def find(self, lat: float, lon: float) -> Optional[BarrioFeature]:
        # GeoJSON usa (lon, lat). Shapely Point(x,y) = Point(lon, lat)
        p = Point(lon, lat)

        for bf in self._features:
            minx, miny, maxx, maxy = bf.bbox
            if not (minx <= lon <= maxx and miny <= lat <= maxy):
                continue

            # covers incluye puntos en el borde
            if bf.geom.covers(p):
                return bf

        return None
