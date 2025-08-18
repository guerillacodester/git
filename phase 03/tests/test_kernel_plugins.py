import os

def test_kernel_fetch_dry_run(tmp_path):
    os.environ['ROCKS0_DRY_RUN'] = '1'
    from host_tool.plugins import kernel_fetch
    assert 'kernel.fetch' in kernel_fetch.PLUGIN['name']

def test_kernel_prepare_report(tmp_path):
    from host_tool.plugins import kernel_prepare
    assert 'kernel.prepare' in kernel_prepare.PLUGIN['name']

def test_kernel_build_debs_dry_run(tmp_path):
    os.environ['ROCKS0_DRY_RUN'] = '1'
    from host_tool.plugins import kernel_build_debs
    assert 'kernel.build.debs' in kernel_build_debs.PLUGIN['name']
