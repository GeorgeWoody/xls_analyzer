import pandas as pd
import json
from fastapi import FastAPI,\
                    UploadFile,\
                    HTTPException,\
                    Query 
                    # Debo saber para que sirve cada una.

from app.analysis.analyzer import analyze_dataframe

app = FastAPI(title="Analizador De Datos")

@app.get("/")
def index():
    return{"mensaje": "API Funcionando Correctamente"}

@app.post("/analyze_file")
def analyze_file(
                    file:UploadFile,
                    sheet:str | None = None,

                    page:int = Query(default=1, ge=1),
                    page_size:int = Query(default=50,ge=1,le=500),
                    
                    filter_column: str | None = None,
                    filter_value: str | None = None,

                    
                    #preview_rows:int = Query(default=10, gt=0,le=100,),                                                            
                 ): # Recibir el archivo del cliente

##### Solo Validación de archivo subido

    if not file.filename or not file.filename.lower().endswith("xlsx"): # Si el archivo no existe o no tiene la extensión xlsx requerida...
        raise HTTPException(status_code=400, detail="El archivo debe tener extensión '.xlsx'") # Realiza un 'raise' de excepción 
    
    try: # Intente...
        with pd.ExcelFile(file.file) as xls:        
            sheet_names = xls.sheet_names
            if sheet is None: #Sino se declara hoja...
                sheet = sheet_names[0]#Hoja por defecto '0', osea la primera
            if sheet not in sheet_names:
                raise HTTPException(status_code=404, detail="La hoja seleccionada no existe")
            df_sheet = pd.read_excel(xls, sheet_name=sheet)            
            
    except HTTPException:
        raise            
    
    except Exception: # Si existe algun error en el archivo o en la lectura de este...
        raise HTTPException(status_code=422,detail="No se pudo leer el archivo Excel") # Envía 'raise' de excepción con mensaje

#####################################



##### Para filtrar, validamos df_sheet como filtered_df, para trabajar con filtros. df_sheet sigue representando el DataFrame completo

    filtered_df = df_sheet

    if filter_column is not None or filter_value is not None: # Validamos que los campos de los parámetros sean correctos (En este caso que no esten vacíos).
        ###Significa: si el usuario proporcionó al menos uno de los dos parámetros, entraremos a comprobar si el filtro está completo.
        ###Utilizamos or porque basta que uno de los dos sea distinto de None.


        ### Esta sentencia (abajo) no la entiendo muy bien. Si no existe filter_column o filter_value está vacío? Porqué filter_column es 'if not' y no 'is None'?
        if not filter_column or filter_value is None:
            raise HTTPException(
                status_code=400,
                detail="Debe indicar la columna y el valor del filtro"
            )

        if filter_column not in df_sheet.columns:
            raise HTTPException(
                status_code=400,
                detail="La columna seleccionadad no existe"
            )

########### filtered_df = df_sheet
########### 
########### if filter_column is not None or filter_value is not None:
########### 
###########     # Tus validaciones existentes...
########### 
###########     condition = df_sheet[filter_column] == filter_value
###########     filtered_df = df_sheet[condition]
########### 
########### Eso antetiormente gpt dijo que debe estar fuera, buscar donde y el porque ahora debe estar dentro



#############################


#### Condición: 
    condition = df_sheet[filter_column] == filter_value # condition vale df_sheet con parámetro filter column. Porque debe ser igual a filter_value?
            #### condition contiene una 'Series' de booleanos. df_sheet con columna filtrada por declaración (p.ej Unidad) la comparo con el filtro declarado, p.ej
            #### o Maternidad, o Urgencias, o Pediatría, etc. Esta condición de True o False se guarda en conditión y tengo un filtro.

    filtered_df = df_sheet[condition] # filtered_df vale al dataframe con parámetro condition validado anteriormente


##### Paginación:
    start = (page - 1)*page_size # porque page -1? porque multiplicado por la cantidad de valires por página?
    ### Porque el usuario utiliza páginas numeradas desde 1, pero Pandas utiliza índices posicionales que comienzan en 0.
    
    
    
    end = (start + page_size) # Porque?
    page_df = filtered_df.iloc[start:end] # Porqué?

    total_pages = (len(filtered_df) + page_size - 1)//page_size # Porque?
    
    
    return {
                "Total Hojas en Libro":sheet_names,

                "Hoja Seleccionada":sheet,
                "Total Filas en Hoja ":len(df_sheet),
                "Filtro De Columna (Cabecera)":filter_column,
                "Valor Filtro Columna":filter_value,
                "analysis":analyze_dataframe(df_sheet),
                "filtered_value_rows":len(filtered_df),
                "filtered_value_analysis":analyze_dataframe(filtered_df),

                #### Esto lo reemplazaremos por 2 paramentros de la función
                #"preview":json.loads(df_sheet.head(preview_rows).to_json(orient="records",date_format="iso")) # .head ????



                "Paginación":{
                    "Página": page,
                    "Cantidad_por_página":page_size,            
                    "Total de Registros":total_pages,
                    "Registros Devueltos":len(page_df),
                },
                
                "preview":json.loads(page_df.to_json(orient="records",date_format="iso")) # .head ????

            }

@app.post("/column_values")
def get_column_values(
    file:UploadFile,
    column:str,
    sheet:str | None=None,
    limit=2 #:int = Query(default=100,gt=0,le=500)
):

    if not file.filename or not file.filename.lower().endswith("xlsx"):
        raise HTTPException(status_code=400, detail="El archivo debe tener extensión 'xlsx'")

    try:
        with pd.ExcelFile(file.file) as xls: #Abrir archivo con Pandas. Con 'with' despues se cierra para no mantener en memoria.
            sheet_names = xls.sheet_names
            if sheet is None:
                sheet = sheet_names[0]
            if sheet not in sheet_names:
                raise HTTPException(
                    status_code=404,
                    detail="Hoja no existe"
                )
            df_sheet = pd.read_excel(xls,sheet_name=sheet)

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=422,
            detail="No se puedo leer el archivo excel")

    if column not in df_sheet:
        raise HTTPException(
            status_code=400,
            detail="La columna seleccionada no existe"
        )

    unique_values = (
        df_sheet[column]
                .dropna()       #(Omite celdas vacias.) Excluye valores ausentes
                .astype(str)    #(Muestra los tipos.) Convierte valores a texto
                .unique()       #(Selección de columnas.) Obtiene valores diferentes
                .tolist()       #(La muestra como json.) Convierte resultados en una lista de Python.
    )

    return{
        "selected_sheet":sheet,
        "column":column,
        "total_unique":len(unique_values),
        "unique_values":unique_values[:limit]
    }

##### Crear función de normalización, para mayusculas/minusculas, tildes y espacios exteriores.

##### Incorporar "Diccionario de Equivalencias" para palabras que hagan la diferencia (como en streamlit)