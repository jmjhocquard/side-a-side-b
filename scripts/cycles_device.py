"""Shared Cycles device selection for the render scripts."""
import bpy, os


def use_gpu(scene):
    """Use the first available Cycles GPU backend, otherwise the CPU. SIDE_A_DEVICE=HIP|OPTIX|CUDA|METAL|ONEAPI|CPU overrides.
    SIDE_A_HIPRT=0 leaves out the ray tracing units of AMD cards: the same picture, about one and a half times slower.
    While the file handover/HOLD exists, nothing is rendered on a graphics card."""
    pr = bpy.context.preferences.addons["cycles"].preferences
    want = os.environ.get("SIDE_A_DEVICE")
    if want != "CPU" and os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "handover", "HOLD")): raise SystemExit("LOCKED: handover/HOLD exists, no rendering on the graphics card")
    for kind in ([want] if want else ["HIP", "OPTIX", "CUDA", "METAL", "ONEAPI"]):
        try: pr.compute_device_type = kind
        except TypeError: continue
        pr.get_devices()
        if any(d.type == kind for d in pr.devices):
            for d in pr.devices: d.use = d.type == kind
            if kind == "HIP" and hasattr(pr, "use_hiprt"): pr.use_hiprt = os.environ.get("SIDE_A_HIPRT", "1") != "0"
            scene.cycles.device, scene.cycles.denoising_use_gpu = "GPU", True
            return kind
    scene.cycles.device = "CPU"
    return "CPU"
