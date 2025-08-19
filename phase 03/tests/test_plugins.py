from host_tool import plugins

def test_plugin_registry_contains_entries():
    names = [p.name for p in plugins.REGISTRY]
    assert "kernel.fetch" in names
    assert "kernel.prepare" in names
    assert "kernel.build.debs" in names
