
import gc
import time
import platform
import psutil
import torch

from datetime import datetime


def get_performance():

    memory = psutil.virtual_memory()

    result = {
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        ),
        "operating_system": platform.system(),
        "python_version": platform.python_version(),
        "cpu_usage": psutil.cpu_percent(interval=0.2),
        "cpu_cores": psutil.cpu_count(),
        "ram_total_gb": round(
            memory.total / 1024**3, 2
        ),
        "ram_used_gb": round(
            memory.used / 1024**3, 2
        ),
        "ram_usage": memory.percent,
        "cuda_available": torch.cuda.is_available(),
        "pytorch_version": torch.__version__,
        "gpu_name": "Not available",
        "gpu_total_gb": 0,
        "gpu_used_gb": 0,
        "gpu_free_gb": 0,
        "gpu_usage": 0
    }

    if torch.cuda.is_available():

        free, total = torch.cuda.mem_get_info()

        used = total - free

        result.update({
            "gpu_name": torch.cuda.get_device_name(0),
            "gpu_total_gb": round(total / 1024**3, 2),
            "gpu_used_gb": round(used / 1024**3, 2),
            "gpu_free_gb": round(free / 1024**3, 2),
            "gpu_usage": round(used / total * 100, 2)
        })

    return result


def optimize_memory():

    before = get_performance()

    from visual_engine import release_visual_model

    release_visual_model()

    gc.collect()

    if torch.cuda.is_available():

        torch.cuda.empty_cache()

    after = get_performance()

    return {
        "success": True,
        "message": "Unused memory cache cleared.",
        "before": before,
        "after": after,
        "gpu_memory_recovered_gb": round(
            after["gpu_free_gb"] -
            before["gpu_free_gb"],
            2
        )
    }


if __name__ == "__main__":

    print("=" * 50)
    print("OMNIVISION AI PERFORMANCE MONITOR")
    print("=" * 50)

    for key, value in get_performance().items():

        print(
            f"{key.replace('_', ' ').title()}: {value}"
        )
