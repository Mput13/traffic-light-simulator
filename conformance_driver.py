"""Thin conformance driver (proveryalka-conformance/1.0, stdio-jsonl-v1).

Delegates every state question to the real domain code in
``traffic_light_simulator.models``.
"""
import json
import sys

from traffic_light_simulator.models import TrafficLight, is_valid_state

PROTOCOL = "proveryalka-conformance/1.0"
SPEC_HASH = "29e426340998a916067ad16b6c0a88f82118198e078dab024f7cf0268c5d71c4"

UNKNOWN_TRANSITION = "UNKNOWN_TRANSITION"
TRANSITION_NOT_ENABLED = "TRANSITION_NOT_ENABLED"
INVALID_STATE = "INVALID_STATE"
EFFECT_OUT_OF_DOMAIN = "EFFECT_OUT_OF_DOMAIN"

STATE_KEYS = ("color", "maintenance")


def state_of(light):
    return {"color": light.get_current_color(), "maintenance": light.in_maintenance()}


def state_ok(state):
    if not isinstance(state, dict) or set(state.keys()) != set(STATE_KEYS):
        return False
    return is_valid_state(state["color"], state["maintenance"])


def handle(request):
    op = request.get("op")

    if op == "probe":
        return {
            "ok": True,
            "protocol": PROTOCOL,
            "spec_hash": SPEC_HASH,
            "language": "python",
            "target_entry": "traffic_light_simulator.models:TrafficLight",
        }

    if op == "initial_state":
        return {"status": "ok", "state": state_of(TrafficLight())}

    if op == "evaluate":
        case_id = request.get("case_id")
        state = request.get("state")
        transition = request.get("transition")
        if not state_ok(state):
            return {"case_id": case_id, "status": "rejected", "code": INVALID_STATE}
        light = TrafficLight.from_state(state["color"], state["maintenance"])
        applied = light.apply_transition(transition)
        if applied is None:
            return {"case_id": case_id, "status": "rejected", "code": UNKNOWN_TRANSITION}
        if not applied:
            return {"case_id": case_id, "status": "rejected", "code": TRANSITION_NOT_ENABLED}
        nxt = state_of(light)
        if not state_ok(nxt):
            return {"case_id": case_id, "status": "rejected", "code": EFFECT_OUT_OF_DOMAIN}
        return {"case_id": case_id, "status": "applied", "next": nxt}

    if op == "replay_trace":
        trace_id = request.get("trace_id")
        light = TrafficLight()
        initial = state_of(light)
        steps = []
        for step in request.get("steps", []):
            transition = step.get("transition") if isinstance(step, dict) else step
            applied = light.apply_transition(transition)
            if applied is None:
                steps.append({"transition": transition, "status": "rejected",
                              "code": UNKNOWN_TRANSITION, "state": state_of(light)})
            elif not applied:
                steps.append({"transition": transition, "status": "rejected",
                              "code": TRANSITION_NOT_ENABLED, "state": state_of(light)})
            else:
                steps.append({"transition": transition, "status": "applied",
                              "next": state_of(light)})
        return {"trace_id": trace_id, "initial_state": initial, "steps": steps}

    return {"ok": False, "error": "unknown_op"}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        request = json.loads(line)
        sys.stdout.write(json.dumps(handle(request)) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
