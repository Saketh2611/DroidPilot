from droidpilot.client import DroidPilotClient


class SequenceAgent:
    def __init__(self):
        self.calls = 0

    def next_action(self, goal, state, history=None):
        self.calls += 1
        return {"type": "done", "reason": "test complete"}


class FakeDevice:
    def observe(self):
        return {
            "screenshot": None,
            "ui_elements": [],
            "current_package": None,
            "device_info": {},
        }


def test_run_goal_reports_each_step():
    progress = []
    client = DroidPilotClient(device=FakeDevice(), agent=SequenceAgent())

    results = client.run_goal(
        "test",
        on_step=lambda step, result: progress.append((step, result["status"])),
    )

    assert len(results) == 1
    assert progress == [(1, "completed")]
