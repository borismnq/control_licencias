from typing import Optional
from pydantic import BaseModel

class RegisterRequest(BaseModel):
    exp: str
    dni: str
    license_type: str
    start: str | None = None
    end: str | None = None

class Register(BaseModel):
    numero_de_orden: str
    exp: str
    dni: str
    avil: str | None = None
    tipo_servidor: str | None = None
    cargo: str | None = None
    nivel_educativo: str | None = None
    institucion_educativa: str | None = None
    license_type: str
    start: str | None = None
    end: str | None = None
    ugel_days: str | None = None
    essalud_days: str | None = None
    total_days: str | None = None

    @property
    def data_list(self):
        return [
            self.numero_de_orden,
            self.exp,
            self.dni,
            self.avil or None,
            self.tipo_servidor or None,
            self.cargo or None,
            self.nivel_educativo or None,
            self.institucion_educativa or None,
            self.license_type,
            self.start,
            self.end,
            self.ugel_days or None,
            self.essalud_days or None,
            self.total_days or None
        ]

class PadronData(BaseModel):
    dni: str
    cod_mod: str
    secuencial: str
    desc_nivel: str
    cod_unidad: str
    nombre_unidad: str
    cod_plaza: str
    apellido_pat: str
    apellido_mat: str
    nombres: str
    apellidos_y_nombres: str
    situacion_laboral: str
    tipo_servidor: str
    cargo: str
    jornada_laboral: int | None = None
    regimen_pension: str
    cod_afp: str
    cups: str | None = None
