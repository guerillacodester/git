import os

def test_kernel_fetch_dry_run(tmp_path):
    os.environ['ROCKS0_DRY_RUN'] = '1'
    from host_tool.plugins import kernel_fetch
    assert kernel_fetch.PLUGIN.name == "kernel.fetch"

def test_kernel_prepare_report(tmp_path):
    from host_tool.plugins import kernel_prepare
    assert kernel_prepare.PLUGIN.name == "kernel.prepare"

def test_kernel_build_debs_dry_run(tmp_path):
    os.environ['ROCKS0_DRY_RUN'] = '1'
    from host_tool.plugins import kernel_build_debs
    assert kernel_build_debs.PLUGIN.name == "kernel.build.debs"
