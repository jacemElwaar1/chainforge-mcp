import os 
from tools.reports.report_utils import generate_pdf_report, generate_excel_report

name = "generate_report"
description = "Generate a report (PDF or Excel) from supplied data or portfolio results."
input_schema = {
    "type":  "object",
    "properties": {
        "title": {"type": "string"},
        "format": {"type": "string", "enum": ["pdf", "excel"], "default": "pdf"},
        "data": {"type": "object", "description": "key-value pairs for summary data"},
        "records": {"type": "array", "items": {"type": "object"}, "description": "List of detailed records"}
    },
    "required" : ["title"] 
}


def handler(args):
    title = args.get("title")
    fmt = args.get("format", "pdf")
    data = args.get("data", {})
    records = args.get("records", [])
    
    
    if fmt == "pdf":
        path = generate_pdf_report(title, data)
    elif fmt == "excel":
        path = generate_excel_report(title, data)
    else:
        return {"content": [{"type": "text",  "text": "Unsuported format"}], "is_error": True}
    
    
    return {
        "content": [
            {"type": "text", "text": f"📄 Report generated successfully: {os.path.basename(path)}"},
            {"type": "json", "data": {"file_path": path, "format": fmt}}
        ],
        "is_error": False
    }
    
    