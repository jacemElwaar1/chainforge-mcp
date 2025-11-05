from db.jobs import job_queue
from tools.reports.generate_report import handler as generate_report

name = "schedule_job"
description = "Schedule a background job (e.g. report generation)."
input_schema = {
    "type": "object",
    "properties": {
        "tool": {"type": "string", "description": "Name of tool to run"},
        "arguments": {"type": "object", "description": "Arguments to pass to the tool"}
    },
    "required": ["tool"]
}

def handler(args):
    tool = args.get("tool")
    job_args = args.get("arguments", {})

    # For demo, we'll allow only report generation.
    if tool == "generate_report":
        job = job_queue.enqueue(generate_report, job_args)
        return {
            "content": [{"type": "text", "text": f"🧾 Job scheduled: {job.id}"}],
            "is_error": False,
            "meta": {"job_id": job.id}
        }
    else:
        return {"content": [{"type": "text", "text": "❌ Unsupported tool"}], "is_error": True}
