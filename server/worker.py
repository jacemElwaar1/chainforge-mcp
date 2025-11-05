from rq import Worker, Queue, Connection
from db.jobs import redis_conn

listen = ["mcp_jobs"]

if __name__ == "__main__":
    print("👷 Worker started, listening for jobs...")
    with Connection(redis_conn):
        worker = Worker(list(map(Queue, listen)))
        worker.work()
