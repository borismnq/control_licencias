import os
import csv
from datetime import datetime
from typing import List, Optional, Union

from models import Register, PadronData

class DataService:
    def __init__(self):
        self.padron_data_list: List[PadronData] = []
        self.pdt_data_list: List[Register] = []
        self.reload()

    def reload(self) -> None:
        self.padron_data_list = self._load_padron_data()
        self.pdt_data_list = self._load_pdt_data()

    def _load_padron_data(self) -> List[PadronData]:
        padron_data_list: List[PadronData] = []
        if not os.path.exists("padron_data.csv"):
            return padron_data_list
        with open("padron_data.csv", "r", encoding="latin-1", newline="") as file:
            reader = csv.reader(file)
            try:
                next(reader)  # headers
            except StopIteration:
                return padron_data_list
            for row in reader:
                padron_data_list.append(PadronData(
                    dni=row[0],
                    cod_mod=row[1],
                    secuencial=row[2],
                    desc_nivel=row[3],
                    cod_unidad=row[4],
                    nombre_unidad=row[5],
                    cod_plaza=row[6],
                    apellido_pat=row[7],
                    apellido_mat=row[8],
                    nombres=row[9],
                    apellidos_y_nombres=row[10],
                    situacion_laboral=row[11],
                    tipo_servidor=row[12],
                    cargo=row[13],
                    jornada_laboral=int(row[14]) if row[14] else None,
                    regimen_pension=row[15],
                    cod_afp=row[16],
                    cups=row[17] if len(row) > 17 and row[17] else None
                ))
        return padron_data_list

    def _load_pdt_data(self) -> List[Register]:
        pdt_data_list: List[Register] = []
        if not os.path.exists("pdt_data.csv"):
            return pdt_data_list
        with open("pdt_data.csv", "r", encoding="latin-1", newline="") as file:
            reader = csv.reader(file)
            try:
                next(reader)  # headers1
                next(reader)  # headers2 if present
            except StopIteration:
                return pdt_data_list
            for row in reader:
                if not row:
                    continue
                if row[0].startswith("*"):
                    continue
                start_date = None
                end_date = None
                try:
                    start_date = datetime.strptime(row[9], "%d-%m-%y").date() if row[9] else None
                except Exception:
                    start_date = datetime.strptime(row[9], "%d/%m/%Y").date() if row[9] else None
                try:
                    end_date = datetime.strptime(row[10], "%d-%m-%y").date() if row[10] else None
                except Exception:
                    end_date = datetime.strptime(row[10], "%d/%m/%Y").date() if row[10] else None
                pdt_data_list.append(Register(
                    numero_de_orden=row[0],
                    exp=row[1],
                    dni=row[2],
                    avil=row[3],
                    tipo_servidor=row[4],
                    cargo=row[5],
                    nivel_educativo=row[6],
                    institucion_educativa=row[7],
                    license_type=row[8],
                    start=start_date.strftime("%d-%m-%y") if start_date else None,
                    end=end_date.strftime("%d-%m-%y") if end_date else None,
                    ugel_days=row[11] or "",
                    essalud_days=row[12] or "",
                    total_days=row[13] or ""
                ))
        return pdt_data_list

    def find_license_by_id(self, license_id: str) -> Optional[Register]:
        for license in self.pdt_data_list:
            if str(license.numero_de_orden) == str(license_id):
                return license
        return None

    def search_in_padron(self, dni: str) -> Union[PadronData, list[PadronData], None]:
        padrones: list[PadronData] = []
        for padron in self.padron_data_list:
            if padron.dni == dni:
                padrones.append(padron)
        if len(padrones) > 1:
            return padrones
        return padrones[0] if padrones else None

    def search_in_pdt(self, dni: str) -> list[Register]:
        return [p for p in self.pdt_data_list if p.dni == dni]

# Singleton instance
data_service = DataService()
