import numpy as np

from solution import simulate


def test_hand_traced_schedule_of_six_requests():
    # cost(b) = 1 + 0.5 b ms; max_batch 3; max_wait 0.5 ms; arrivals 0, 0.2, 0.4, 3.0, 3.2, 9.0
    # batch 1: start 0, takes 0, 0.2, 0.4 (all <= 0.5) -> FULL at 0.4, runs 0.4 -> 2.9;       latencies 2.9, 2.7, 2.5
    # batch 2: worker free at 2.9, next arrival 3.0 -> start 3.0; takes 3.0, 3.2 (<= 3.5), not 9.0 -> waits until 3.5,
    #          runs 3.5 -> 5.5 (cost 2.0);                                                      latencies 2.5, 2.3
    # batch 3: start 9.0 (worker idle), alone; waits until 9.5, cost 1.5 -> 11.0;                latency 2.0
    lat, sizes = simulate([0, 0.2, 0.4, 3.0, 3.2, 9.0], lambda b: 1 + 0.5 * b, max_batch=3, max_wait=0.5)
    assert sizes == [3, 2, 1], f"Batch sizes {sizes}, expected [3, 2, 1]. A full batch starts when it is full; a partial one waits max_wait after its first request."
    assert np.allclose(lat, [2.9, 2.7, 2.5, 2.5, 2.3, 2.0]), f"Latencies {np.round(lat, 3).tolist()}, expected [2.9, 2.7, 2.5, 2.5, 2.3, 2.0] (latency = finish time - arrival time)."


def test_max_batch_one_is_a_plain_fifo_queue():
    arrivals = [0.0, 0.2, 0.3, 5.0]
    lat, sizes = simulate(arrivals, lambda b: 1 + 0.1 * b, max_batch=1)
    assert sizes == [1, 1, 1, 1], "max_batch = 1 serves one request per batch."
    assert np.allclose(lat, [1.1, 2.0, 3.0, 1.1]), f"{np.round(lat, 3).tolist()}: request 1 waits for request 0 (done at 1.1), request 2 waits for request 1 (done at 2.2)... latency = done - arrival."


def test_take_what_is_waiting():
    lat, sizes = simulate([0, 0.2, 0.3, 5], lambda b: 1 + 0.1 * b, max_batch=8)
    assert sizes == [1, 2, 1], "Request 0 starts alone (nobody else has arrived); requests 1 and 2 are both waiting when the worker is free at 1.1."
    assert np.allclose(lat, [1.1, 2.1, 2.0, 1.1]), f"{np.round(lat, 3).tolist()}"


def test_waiting_adds_delay_to_the_first_request():
    lat, sizes = simulate([0, 0.2, 0.3, 5], lambda b: 1 + 0.1 * b, max_batch=8, max_wait=1.0)
    assert sizes == [3, 1], f"With max_wait = 1 ms the first three requests share a batch: {sizes}."
    assert np.allclose(lat, [2.3, 2.1, 2.0, 2.1]), f"{np.round(lat, 3).tolist()}: request 0 now takes 2.3 ms (1.0 waiting + 1.3 computing); the lone request 3 also waits 1.0 ms for neighbours."


def test_an_arrival_exactly_at_the_deadline_joins_the_batch():
    lat, sizes = simulate([0.0, 1.0], lambda b: 1.0, max_batch=8, max_wait=1.0)
    assert sizes == [2], "A request that arrives exactly at start + max_wait still joins (<=, not <)."
    assert np.allclose(lat, [2.0, 1.0]), f"{lat.tolist()}"


def test_an_idle_worker_restarts_at_the_next_arrival():
    lat, sizes = simulate([0.0, 100.0], lambda b: 2.0, max_batch=4)
    assert np.allclose(lat, [2.0, 2.0]) and sizes == [1, 1], "A late request meets an idle worker: latency = cost only."


def test_overload_makes_the_queue_grow_without_bound_for_a_single_server():
    arrivals = np.arange(200) * 0.5                       # one request every 0.5 ms, each takes 1 ms alone
    lat, _ = simulate(arrivals, lambda b: 1.0, max_batch=1)
    assert lat[-1] > 50, "One at a time cannot keep up (1 ms per request, 2 requests per ms): latency must keep growing."
    lat8, sizes8 = simulate(arrivals, lambda b: 1.0, max_batch=8)
    assert lat8.max() < 10, "With batches of up to 8 at a flat cost the same traffic is easy."
