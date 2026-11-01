from droidpilot.actions.models import LaunchAppAction, PressAction, TapAction, TypeAction
from droidpilot.actions.validator import ActionValidator


def test_tap_action_is_valid():
    action = TapAction(target={"text": "Chrome"})
    assert action.type == "tap"
    assert action.target.text == "Chrome"


def test_type_action_is_valid():
    action = TypeAction(text="iQOO")
    assert action.type == "type"
    assert action.text == "iQOO"


def test_launch_app_action_is_valid():
    action = LaunchAppAction(package="com.android.chrome")
    assert action.type == "launch_app"
    assert action.package == "com.android.chrome"


def test_validator_rejects_invalid_action():
    validator = ActionValidator()
    try:
        validator.validate({"type": "tap", "target": {"text": ""}})
        raise AssertionError("Expected validation error")
    except ValueError:
        pass


def test_validator_accepts_press_action():
    validator = ActionValidator()
    action = validator.validate({"type": "press", "key": "enter"})
    assert isinstance(action, PressAction)
    assert action.key == "enter"


def test_tap_action_requires_coordinate_pair():
    validator = ActionValidator()
    try:
        validator.validate({"type": "tap", "target": {"x": 10}})
        raise AssertionError("Expected validation error")
    except ValueError:
        pass


def test_tap_action_rejects_coordinates_outside_screen():
    from droidpilot.device.uiautomator import UIAutomatorDevice

    class FakeDevice:
        info = {"displayWidth": 1920, "displayHeight": 1080}

        def click(self, x, y):
            raise AssertionError("Out-of-range tap should not be sent")

    device = UIAutomatorDevice()
    device._device = FakeDevice()
    try:
        device.tap({"x": 1920, "y": 200})
        raise AssertionError("Expected out-of-range coordinate error")
    except ValueError as exc:
        assert "outside the screen bounds" in str(exc)


def test_coordinate_tap_must_match_clickable_ui_element():
    from droidpilot.device.uiautomator import UIAutomatorDevice

    class FakeDevice:
        info = {"displayWidth": 1920, "displayHeight": 1080}

        def click(self, x, y):
            raise AssertionError("Ungrounded tap should not be sent")

    device = UIAutomatorDevice()
    device._device = FakeDevice()
    device._last_elements = [
        {"clickable": True, "bounds": (1240, 144, 1776, 256)}
    ]

    try:
        device.tap({"x": 100, "y": 100})
        raise AssertionError("Expected ungrounded coordinate error")
    except ValueError as exc:
        assert "do not fall within any clickable UI element" in str(exc)
