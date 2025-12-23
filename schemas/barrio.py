from pydantic import BaseModel, Field

class UbicacionIn(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)

class BarrioOut(BaseModel):
    encontrado: bool
    barrio: str | None = None
    id_renabap: int | None = None
    barrios: list[str] | None = None
