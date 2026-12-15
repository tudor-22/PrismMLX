"""Hardware-aware serving defaults."""
import mlx.core as mx


def is_a18_pro(device_name=None):
    """Return whether this process is running on an Apple A18 Pro GPU."""
    if device_name is None:
        try:
            device_name = mx.device_info().get("device_name", "")
        except (RuntimeError, TypeError):
            return False
    return str(device_name) == "Apple A18 Pro"
