from db.jobs import redis_conn
from rq.job import Job

name = "check_job_status"
description = "Check the status or result of a background job."
input_schema = {
    "type": "object",
    "properties": {"job_id": {"type": "string"}},
    "required": ["job_id"]
}

def handler(args):
    job_id = args.get("job_id")
    try:
        job = Job.fetch(job_id, connection=redis_conn)
    except Exception:
        return {"content": [{"type": "text", "text": "⚠️ Job not found"}], "is_error": True}

    status = job.get_status()
    result = job.result
    return {
        "content": [
            {"type": "json", "data": {"status": status, "result": result}},
            {"type": "text", "text": f"📊 Job status: {status}"}
        ],
        "is_error": False
    }
