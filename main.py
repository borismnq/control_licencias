from datetime import datetime
from fastapi import FastAPI, Request, Form, status, HTTPException, UploadFile, File
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from typing import Optional
import os
import csv
import shutil
from models import RegisterRequest, Register, PadronData
from services import data_service

def load_padron_data():
    return data_service.padron_data_list
    print("LOADING PADRON")
    padron_data_list = []
    with open("padron_data.csv", "r", encoding="latin-1", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)
        for row in reader:
            # print(row)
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
                cups=row[17] if row[17] else None
            ))
        print(f"Cargados {len(padron_data_list)} padrones")
    return padron_data_list
def load_pdt_data():
    return data_service.pdt_data_list
    print("LOADING PDT ...")
    pdt_data_list = []
    if not os.path.exists("pdt_data.csv"):
        return []
    with open("pdt_data.csv", "r", encoding="latin-1", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)
        headers2 = next(reader)
        for row in reader:
            # print("=========")
            # print(f"{row=}")
            if row[0].startswith("*"):
                print("Ignoring header row")
                continue
            start_date= None
            end_date= None
            try:
                start_date=datetime.strptime(row[9], "%d-%m-%y").date() if row[9] else None
            except Exception as e:
                start_date=datetime.strptime(row[9], "%d/%m/%Y").date() if row[9] else None
            try:
                end_date=datetime.strptime(row[10], "%d-%m-%y").date() if row[10] else None
            except Exception as e:
                end_date=datetime.strptime(row[10], "%d/%m/%Y").date() if row[10] else None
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
        print(f"Cargados {len(data_service.pdt_data_list)} pdt")
    return pdt_data_list

def app():
    return FastAPI()
app = app()
templates = Jinja2Templates(directory="templates")

global padron_data_list
padron_data_list = load_padron_data()
pdt_data_list = load_pdt_data()

def reload_patron_and_pdt_data():
    global padron_data_list, pdt_data_list
    data_service.reload()
    padron_data_list = load_padron_data()
    pdt_data_list = load_pdt_data()
    return {"status": "success", "message": "Data reloaded successfully"}

def save_pdt_data(data):
    """Save the updated data back to the CSV file"""
    if not data:
        return False
    
    try:
        with open("pdt_data.csv", "w", newline="", encoding="latin-1") as file:
            writer = csv.writer(file)
            # Write headers if needed
            if data:
                writer.writerow([
                    "numero_de_orden", "exp", "dni", "avil", "tipo_servidor",
                    "cargo", "nivel_educativo", "institucion_educativa",
                    "license_type", "start", "end", "ugel_days", "essalud_days", "total_days"
                ])
                for item in data:
                    writer.writerow(item.data_list)
        return True
    except Exception as e:
        print(f"Error saving data: {e}")
        return False

def find_license_by_id(license_id: str) -> Optional[Register]:
    """Find a license by its numero_de_orden"""
    return data_service.find_license_by_id(license_id)

def search_in_padron(dni:str):
    return data_service.search_in_padron(dni)

def search_in_pdt(dni:str):
    return data_service.search_in_pdt(dni)

 
@app.post("/reload")
def reload_data():
    reload_patron_and_pdt_data()
    return {"success": True}
async def register_license(register_request: RegisterRequest):
    # save in a .csv file
    print(register_request.start)
    start_date = datetime.strptime(register_request.start, "%d-%m-%y").date()
    end_date = datetime.strptime(register_request.end, "%d-%m-%y").date()
    required_license_days = (end_date - start_date).days
    padron_data = search_in_padron(register_request.dni)
    if type(padron_data)==type(list) and len(padron_data)>1:
        print(f"{len(padron_data)} padrones encontrados")
        for index, padron in enumerate(padron_data):
            print("=========")
            print(f"#: {index+1}")
            print("Nombre: ", padron.apellidos_y_nombres)
            print("Institucion educativa: ", padron.institucion_educativa)
            print("Cargo: ", padron.cargo)
        required_index = int(input("Elige un # de padron"))
        padron_data = padron_data[required_index-1]
    if padron_data:
        print("Padron encontrado")
        print(f"{padron_data=}")
        print(f"{data_service.pdt_data_list[-1]=}")
        register = Register(
            numero_de_orden = str(int(data_service.pdt_data_list[-1].numero_de_orden)+1) if len(data_service.pdt_data_list)>0 else "000000000",
            exp=register_request.exp,
            dni=register_request.dni,
            license_type=register_request.license_type,
            start=register_request.start,
            end=register_request.end
        )
        # register.
        register.avil = padron_data.apellidos_y_nombres
        register.tipo_servidor = padron_data.tipo_servidor
        register.cargo = padron_data.cargo
        register.nivel_educativo = padron_data.desc_nivel
        register.institucion_educativa = padron_data.nombre_unidad
        pdts = search_in_pdt(register_request.dni)
        total_ugel_days = 0
        for p in pdts:
            try:
                total_ugel_days += int(p.ugel_days) if p.ugel_days else 0
            except:
                total_ugel_days += 0
        
        if register_request.license_type == "MATERNIDAD":
            register.ugel_days = 0
            register.essalud_days = required_license_days
            register.total_days = required_license_days
        else:
            if total_ugel_days >= 20:
                register.ugel_days = 0
                register.essalud_days = required_license_days
                register.total_days = required_license_days
            else:
                to_complete_days = 20 - total_ugel_days
                if required_license_days <= to_complete_days:
                    register.ugel_days = required_license_days
                    register.essalud_days = 0
                    register.total_days = required_license_days
                else:
                    remaining = required_license_days - to_complete_days
                    register.ugel_days = to_complete_days
                    register.essalud_days = remaining
                    register.total_days = to_complete_days + remaining
        print(f"{register=}")
        import os
        with open("pdt_data.csv", "ab+") as f:
            f.seek(0, os.SEEK_END)
            if f.tell() > 0:
                f.seek(-1, os.SEEK_END)
                if f.read(1) != b"\n":
                    f.write(b"\n")

        with open("pdt_data.csv", "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(register.data_list)
        data_service.reload()
        pdt_data_list = load_pdt_data()
    else:
        print("Padron no encontrado")
        pass

    # with open("data.csv", "a", newline="") as file:
    #     writer = csv.writer(file)
    #     writer.writerow(register.data_list)
    return {"success":True, "registro":register.model_dump()}

@app.get("/", response_class=HTMLResponse)
async def search_page(request: Request, dni: str = ""):
    results = []
    if dni:
        search_dni = dni.lower()
        results = [item for item in data_service.pdt_data_list if search_dni in item.dni.lower()]
    return templates.TemplateResponse("base.html", {
        "request": request,
        "results": results,
        "dni_query": dni,
        "total_records": len(data_service.pdt_data_list)
    })

@app.get("/register", response_class=HTMLResponse)
async def show_register_form(
    request: Request,
    message: str = "",
    message_type: str = "",
    dni: str = "",
    exp: str = "",
    license_type: str = "",
    start: str = "",
    end: str = ""
):
    return templates.TemplateResponse("register.html", {
        "request": request,
        "message": {"text": message, "type": message_type} if message else None,
        "form_data": {
            "dni": dni,
            "exp": exp,
            "license_type": license_type,
            "start": start,
            "end": end
        } if any([dni, exp, license_type, start, end]) else None
    })

@app.post("/register")
async def handle_register_form(
    request: Request,
    dni: str = Form(...),
    exp: str = Form(...),
    license_type: str = Form(...),
    start: str = Form(...),
    end: str = Form(...)
):
    try:
        # Convert dates to the required format (DD-MM-YY)
        start_date = datetime.strptime(start, "%Y-%m-%d").strftime("%d-%m-%y")
        end_date = datetime.strptime(end, "%Y-%m-%d").strftime("%d-%m-%y")
        
        # Create register request
        register_request = RegisterRequest(
            dni=dni,
            exp=exp,
            license_type=license_type,
            start=start_date,
            end=end_date
        )
        
        # Call the existing register_license function
        result = await register_license(register_request)
        
        if result.get("success"):
            # Reload data to include the new registration
            reload_patron_and_pdt_data()
            return templates.TemplateResponse("register.html", {
                "request": request,
                "message": {
                    "text": "¡Licencia registrada exitosamente!",
                    "type": "success"
                }
            })
        else:
            raise Exception("Error al registrar la licencia")
            
    except Exception as e:
        import traceback
        print(f"Error: {e}")
        print(traceback.format_exc())
        
        # Return form with error message and previous input
        return templates.TemplateResponse("register.html", {
            "request": request,
            "form_data": {
                "dni": dni,
                "exp": exp,
                "license_type": license_type,
                "start": start,
                "end": end
            },
            "message": {
                "text": f"Error al procesar la solicitud: {str(e)}",
                "type": "danger"
            }
        })

@app.get("/search", response_class=HTMLResponse)
async def search(request: Request, dni: str = ""):
    results = []
    if dni:
        search_dni = dni.lower()
        results = [item for item in data_service.pdt_data_list if search_dni in item.dni.lower()]
    return templates.TemplateResponse("base.html", {
        "request": request,
        "results": results,
        "dni_query": dni,
        "total_records": len(data_service.pdt_data_list)
    })

@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request, message: str = "", message_type: str = ""):
    return templates.TemplateResponse(
        "upload.html",
        {
            "request": request,
            "message": {"text": message, "type": message_type} if message else None
        }
    )

@app.post("/upload", response_class=HTMLResponse)
async def handle_upload(
    request: Request,
    file_type: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        if file_type not in ("padron", "pdt"):
            return await upload_page(request, "Tipo de archivo inválido", "danger")

        filename = "padron_data.csv" if file_type == "padron" else "pdt_data.csv"

        # Validate extension or content type (best-effort)
        if not file.filename.lower().endswith(".csv"):
            return await upload_page(request, "El archivo debe ser .csv", "danger")

        # Save uploaded file atomically
        temp_path = filename + ".tmp"
        with open(temp_path, "wb") as out_file:
            shutil.copyfileobj(file.file, out_file)

        # Backup existing file by renaming with timestamp
        backup_name = None
        if os.path.exists(filename):
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            base = filename[:-4] if filename.lower().endswith(".csv") else filename
            backup_name = f"{base}_{ts}.csv"
            os.replace(filename, backup_name)

        # Replace with new file
        os.replace(temp_path, filename)

        # Reload in-memory data
        reload_patron_and_pdt_data()

        success_msg = f"Archivo {filename} cargado y datos recargados correctamente"
        if backup_name:
            success_msg += f". Copia previa guardada como {backup_name}"
        return await upload_page(request, success_msg, "success")
    except Exception as e:
        return await upload_page(
            request,
            f"Error al cargar el archivo: {str(e)}",
            "danger"
        )

@app.get("/edit/{license_id}", response_class=HTMLResponse)
async def edit_license_form(request: Request, license_id: str, dni_query: str = ""):
    license = find_license_by_id(license_id)
    if not license:
        raise HTTPException(status_code=404, detail="Licencia no encontrada")
    
    # Format dates for HTML date input (YYYY-MM-DD)
    try:
        start_date = datetime.strptime(license.start, "%d-%m-%y").strftime("%Y-%m-%d")
        end_date = datetime.strptime(license.end, "%d-%m-%y").strftime("%Y-%m-%d") if license.end else ""
    except:
        start_date = license.start or ""
        end_date = license.end or ""
    
    form_data = {
        "dni": license.dni,
        "exp": license.exp,
        "license_type": license.license_type,
        "start": start_date,
        "end": end_date,
        "numero_de_orden": license.numero_de_orden
    }
    
    return templates.TemplateResponse("edit_license.html", {
        "request": request,
        "form_data": form_data,
        "license_id": license_id,
        "dni_query": dni_query
    })

@app.post("/update/{license_id}")
async def update_license(
    request: Request,
    license_id: str,
    dni: str = Form(...),
    exp: str = Form(...),
    license_type: str = Form(...),
    start: str = Form(...),
    end: str = Form(...),
    dni_query: str = Form(None)
):
    try:
        # Find the license to update
        license = find_license_by_id(license_id)
        if not license:
            raise HTTPException(status_code=404, detail="Licencia no encontrada")
        
        # Update basic fields
        license.dni = dni
        license.exp = exp
        license.license_type = license_type
        
        # Parse input dates and convert to required format
        start_dt = datetime.strptime(start, "%Y-%m-%d").date()
        end_dt = datetime.strptime(end, "%Y-%m-%d").date()
        if end_dt < start_dt:
            raise HTTPException(status_code=400, detail="La fecha de fin no puede ser anterior a la fecha de inicio")
        license.start = start_dt.strftime("%d-%m-%y")
        license.end = end_dt.strftime("%d-%m-%y")
        
        # Recalculate day metrics
        required_license_days = (end_dt - start_dt).days
        # Sum UGEL days for this DNI excluding the current record
        existing_pdts = [p for p in data_service.pdt_data_list if p.dni == dni and str(p.numero_de_orden) != str(license_id)]
        total_ugel_days = 0
        for p in existing_pdts:
            try:
                total_ugel_days += int(p.ugel_days) if p.ugel_days else 0
            except:
                total_ugel_days += 0
        
        if license_type == "MATERNIDAD":
            license.ugel_days = 0
            license.essalud_days = required_license_days
            license.total_days = required_license_days
        else:
            if total_ugel_days >= 20:
                license.ugel_days = 0
                license.essalud_days = required_license_days
                license.total_days = required_license_days
            else:
                to_complete_days = 20 - total_ugel_days
                if required_license_days <= to_complete_days:
                    license.ugel_days = required_license_days
                    license.essalud_days = 0
                    license.total_days = required_license_days
                else:
                    remaining = required_license_days - to_complete_days
                    license.ugel_days = to_complete_days
                    license.essalud_days = remaining
                    license.total_days = to_complete_days + remaining
        
        # Save the updated data
        if not save_pdt_data(data_service.pdt_data_list):
            raise Exception("Error al guardar los cambios")
        
        # Reload data
        reload_patron_and_pdt_data()
        
        redirect_dni = dni_query if dni_query else dni
        return RedirectResponse(
            url=f"/?dni={redirect_dni}&message=Licencia+actualizada+correctamente&message_type=success",
            status_code=status.HTTP_303_SEE_OTHER
        )
    except Exception as e:
        return templates.TemplateResponse("edit_license.html", {
            "request": request,
            "form_data": {
                "dni": dni,
                "exp": exp,
                "license_type": license_type,
                "start": start,
                "end": end,
                "numero_de_orden": license_id
            },
            "message": {"text": f"Error al actualizar la licencia: {str(e)}", "type": "danger"},
            "license_id": license_id,
            "dni_query": dni_query or ""
        }, status_code=400)

@app.post("/delete/{license_id}")
async def delete_license(license_id: str, dni_query: str = Form(None)):
    try:
        
        # Find and remove the license
        license = find_license_by_id(license_id)
        if not license:
            raise HTTPException(status_code=404, detail="Licencia no encontrada")
        
        original_dni = license.dni
        # Remove the license from the list
        data_service.pdt_data_list = [item for item in data_service.pdt_data_list if str(item.numero_de_orden) != str(license_id)]
        
        # Save the updated data
        if not save_pdt_data(data_service.pdt_data_list):
            raise Exception("Error al guardar los cambios")
        
        # Reload data
        reload_patron_and_pdt_data()
        
        redirect_dni = dni_query if dni_query else original_dni
        return RedirectResponse(
            url=f"/?dni={redirect_dni}&message=Licencia+eliminada+correctamente&message_type=success",
            status_code=status.HTTP_303_SEE_OTHER
        )
    except Exception as e:
        redirect_suffix = f"&dni={dni_query}" if dni_query else ""
        return RedirectResponse(
            url=f"/?message=Error+al+eliminar+la+licencia:+{str(e)}&message_type=danger{redirect_suffix}",
            status_code=status.HTTP_303_SEE_OTHER
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
