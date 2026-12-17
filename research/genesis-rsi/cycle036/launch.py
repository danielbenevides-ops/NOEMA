"""Offline by default. The only paid path imports the SDK after validation."""
import argparse
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from contextlib import suppress


def estimate_cents(minutes, workers):
    if not (1 <= minutes <= 480 and 1 <= workers <= 3):
        raise ValueError("1..480 minutes and 1..3 workers required")
    # USD in 1e-8 units per second, with 60 s allowance per worker.
    units = (15000 + 1310 + 2*222) * (minutes*60 + 60) * workers
    return (units+999999)//1000000


def dispatch(worker, minutes, workers):
    run_id = uuid.uuid4().hex
    deadline = time.time()+minutes*60
    print("Run", run_id, "deadline UTC epoch", deadline, flush=True)
    calls = []
    pool = ThreadPoolExecutor(max_workers=workers)
    try:
        for i in range(workers):
            calls.append(worker.spawn(i, run_id, deadline))
        results = [pool.submit(call.get) for call in calls]
        for future in as_completed(results, timeout=max(1, deadline-time.time()+10)):
            result = future.result()
            print(result, flush=True)
            if result.get("expired") or result.get("stalled") or not result.get("completed"):
                raise RuntimeError("Unproductive shard, stopping group")
    except BaseException:
        for call in calls:
            with suppress(Exception):
                call.cancel(terminate_containers=True)
        raise
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--minutes", type=int, default=5)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--budget-cents", type=int, default=0)
    parser.add_argument("--confirm-paid", action="store_true")
    args = parser.parse_args(argv)
    cents = estimate_cents(args.minutes, args.workers)
    print(f"T4 estimate with 60s margin: USD {cents/100:.2f}. Not a billing cap.")
    if not args.confirm_paid:
        print("Offline preview. No Modal connection.")
        return
    if args.budget_cents < cents:
        raise ValueError("Missing or insufficient budget")
    from night import app, worker
    with app.run():
        dispatch(worker, args.minutes, args.workers)


if __name__ == "__main__":
    main()
