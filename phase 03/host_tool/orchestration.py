import logging
from host_tool.plugins import kernel_fetch, kernel_prepare, kernel_build_debs

# Registry of all known plugins
REGISTRY = {
    "kernel.fetch": kernel_fetch.PLUGIN,
    "kernel.prepare": kernel_prepare.PLUGIN,
    "kernel.build.debs": kernel_build_debs.PLUGIN,
}

def run_pipeline(ctx: dict, steps: list[str]):
    """
    Run a sequence of plugin steps in order.
    Each step name must exist in REGISTRY.
    Returns dict of step results.
    """
    console, log = ctx.get("console"), ctx.get("log") or logging.getLogger(__name__)
    results = {}

    for step in steps:
        plugin = REGISTRY.get(step)
        if not plugin:
            raise ValueError(f"Unknown step: {step}")

        if console:
            console.print(f"[blue]>> Running step:[/blue] {step}")
        try:
            plugin.run(ctx)
            results[step] = {"ok": True}
            if log:
                log.info(f"{step} completed ok")
        except Exception as e:
            results[step] = {"ok": False, "error": str(e)}
            if log:
                log.error(f"{step} failed: {e}")
            break  # stop pipeline on failure

    return results
