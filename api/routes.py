from fastapi import APIRouter
from schemas.barrio import UbicacionIn, BarrioOut
from services.barrios_service import BarriosService

router = APIRouter()
service = BarriosService()

@router.get("/health")
def health():
    return {"status": "ok"}

@router.get("/barrios", response_model=list[str])
def listar_barrios():
    return service.barrios()

@router.post("/resolver", response_model=BarrioOut)
def resolver(payload: UbicacionIn):
    res = service.resolver(payload.lat, payload.lon)
    if res is None:
        return BarrioOut(encontrado=False, barrio=None, barrios=service.barrios())
    return res
