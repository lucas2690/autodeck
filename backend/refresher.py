import xlwings as xw

from paths import DATA_FILE


def refresh():
    """
    Abre a planilha no Excel, desativa BackgroundQuery em todas as conexões
    para forçar refresh síncrono, executa RefreshAll e salva.
    Requer Excel instalado (Windows ou macOS).
    """
    with xw.App(visible=False) as app:
        wb = app.books.open(str(DATA_FILE))

        for conn in wb.api.Connections:
            try:
                conn.OLEDBConnection.BackgroundQuery = False
            except Exception:
                pass
            try:
                conn.ODBCConnection.BackgroundQuery = False
            except Exception:
                pass

        wb.api.RefreshAll()
        app.api.CalculateUntilAsyncQueriesDone()

        wb.save()
        wb.close()
