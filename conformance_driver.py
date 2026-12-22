import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from traffic_light_simulator.models import TrafficLight

PROTOCOL = "proveryalka-conformance/1.0"
SPEC_HASH = "c2e98962b6c1dd33a09f23e2ee1d5dca57fe0e211932b36784d1c6dc5faf5444"
LANGUAGE = "python"
TARGET_ENTRY = "traffic_light_simulator.models.TrafficLight"

TRANSITION_METHODS = {
    "enter_maintenance": "enter_maintenance",
    "exit_maintenance": "exit_maintenance",
    "red_to_green": "red_to_green",
    "green_to_yellow": "green_to_yellow",
    "yellow_to_red": "yellow_to_red",
}

STATE_KEYS = {"color", "in_maintenance"}


def state_of(light):
    return {
        "color": light.current_color,
        "in_maintenance": light.in_maintenance,
    }


def validate_state(state):
    if not isinstance(state, dict):
        return False
    if set(state.keys()) != STATE_KEYS:
        return False
    if state["color"] not in TrafficLight.VALID_COLORS:
        return False
    if type(state["in_maintenance"]) is not bool:
        return False
    return True


def light_from_state(state):
    light = TrafficLight(initial_color=state["color"])
    light.in_maintenance = state["in_maintenance"]
    return light


def apply_transition(state, transition):
    if transition not in TRANSITION_METHODS:
        return "rejected", "UNKNOWN_TRANSITION", None
    light = light_from_state(state)
    applied = getattr(light, TRANSITION_METHODS[transition])()
    if not applied:
        return "rejected", "TRANSITION_NOT_ENABLED", None
    return "applied", None, state_of(light)


def evaluate(state, transition, case_id=None):
    response = {}
    if case_id is not None:
        response["case_id"] = case_id
    if not validate_state(state):
        response["status"] = "rejected"
        response["code"] = "INVALID_STATE"
        return response
    status, code, nxt = apply_transition(state, transition)
    response["status"] = status
    if status == "applied":
        response["next"] = nxt
    else:
        response["code"] = code
    return response


def step_transition(step):
    if isinstance(step, str):
        return step
    if isinstance(step, dict):
        for key in ("transition", "action", "name"):
            if key in step:
                return step[key]
    return None


def handle(request):
    op = request.get("op")

    if op == "probe":
        return {
            "ok": True,
            "protocol": PROTOCOL,
            "spec_hash": SPEC_HASH,
            "language": LANGUAGE,
            "target_entry": TARGET_ENTRY,
        }

    if op == "initial_state":
        light = TrafficLight()
        return {"status": "ok", "state": state_of(light)}

    if op == "evaluate":
        return evaluate(
            request.get("state"),
            request.get("transition"),
            case_id=request.get("case_id"),
        )

    if op == "replay_trace":
        initial_light = TrafficLight()
        initial_state = state_of(initial_light)
        current_state = dict(initial_state)
        results = []
        for step in request.get("steps", []):
            transition = step_transition(step)
            entry = {"transition": transition}
            if not validate_state(current_state):
                entry["status"] = "rejected"
                entry["code"] = "INVALID_STATE"
            else:
                status, code, nxt = apply_transition(current_state, transition)
                entry["status"] = status
                if status == "applied":
                    entry["next"] = nxt
                    current_state = nxt
                else:
                    entry["code"] = code
            results.append(entry)
        return {
            "trace_id": request.get("trace_id"),
            "initial_state": initial_state,
            "steps": results,
        }

    return {"status": "error", "code": "UNKNOWN_OPERATION"}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle(request)
        except Exception as exc:  # pragma: no cover - defensive
            response = {"status": "error", "code": "INVALID_REQUEST", "message": str(exc)}
        sys.stdout.write(json.dumps(response) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
