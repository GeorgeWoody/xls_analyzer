import pandas as pd

def analyze_dataframe(df_sheet:pd.DataFrame) -> dict: # Esta función recibe un DataFrame y devuelve un 'diccionario'.
    results = {
        "rows":len(df_sheet),
        "columns":len(df_sheet.columns),
        "columns_names":df_sheet.columns.to_list(),
        "data_types":df_sheet.dtypes.astype(str).to_dict(), # ¿Que función a df_sheet 'dtypes', 'astype(¿como string? pero que hace realmente)', y to_dict()?
        "nulls":df_sheet.isna().sum().to_dict(),
        "duplicated_rows":int(df_sheet.duplicated().sum()),
        "total_nulls":int(df_sheet.isna().sum(axis=1).sum(axis=0)),
        #"columns_with_nulls":(df_sheet.isna().sum()>0).sum()
    }

    result = (df_sheet.isna().sum()>0).sum()
    print(result)
    print(type(result))

    return results
