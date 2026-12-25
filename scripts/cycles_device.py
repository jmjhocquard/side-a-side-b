"""Shared Cycles device selection for the render scripts."""
import bpy, os


def use_gpu(scene):
    """Use the first available Cycles GPU backend, otherwise the CPU. SIDE_A_DEVICE=HIP|OPTIX|CUDA|METAL|ONEAPI|CPU overrides."""
    pr = bpy.context.preferences.addons["cycles"].preferences
    want = os.environ.get("SIDE_A_DEVICE")
    for kind in ([want] if want else ["HIP", "OPTIX", "CUDA", "METAL", "ONEAPI"]):
        try: pr.compute_device_type = kind
        except TypeError: continue
        pr.get_devices()
        if any(d.type == kind for d in pr.devices):
            for d in pr.devices: d.use = d.type == kind
            scene.cycles.device, scene.cycles.denoising_use_gpu = "GPU", True
            return kind
    scene.cycles.device = "CPU"
    return "CPU"
