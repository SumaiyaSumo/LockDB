from benchmark import measure
from crash_demo import crash_demo
from experiments import run_all
from models import Transfer
from transactions import transfer


def handle(db, request):
    action = request.get("action")
    if action == "benchmark":
        return run_all()
    if action == "cycle":
        policy = request["policy"]
        if policy not in ("Adaptive", "Newest"):
            raise ValueError("Invalid victim policy")
        metrics, trace = measure(policy, 2, 1, True)
        return {"metrics": metrics, "events": trace}
    if action == "crash":
        return {"events": crash_demo()}
    if action == "transfer":
        job = Transfer(int(request["source"]), int(request["target"]),
                       int(request["amount"]))
        transfer(db, job)
    elif action == "checkpoint":
        db.checkpoint()
        db.events.write(f"Checkpoint at commit {db.sequence}")
    elif action != "status":
        raise ValueError("Unknown operation")
    return {
        "balances": db.balances,
        "metrics": {"commits": db.sequence, "replayed": db.replayed,
                    "total": sum(db.balances)},
        "events": db.events.history()[-15:],
    }
