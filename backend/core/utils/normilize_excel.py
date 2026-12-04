from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

def clean_value(value):
    if isinstance(value, str):
        return ILLEGAL_CHARACTERS_RE.sub("", value)
    return value

def append_row(ws, values):
    ws.append([clean_value(v) for v in values])

    for cell in ws[ws.max_row]:
        if isinstance(cell.value, str):
            cell.data_type = 's'
