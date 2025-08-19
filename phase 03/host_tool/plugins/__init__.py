from . import kernel_fetch, kernel_prepare, kernel_build_debs

REGISTRY = [
    kernel_fetch.PLUGIN,
    kernel_prepare.PLUGIN,
    kernel_build_debs.PLUGIN,
]
