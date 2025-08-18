from host_tool.core.plugins import discover_plugins

def test_discovery():
    plugins = discover_plugins()
    assert "env.check" in plugins
    assert "hello.world" in plugins

def test_hello_world(tmp_path):
    from host_tool.plugins.hello_world import PLUGIN
    ctx = {"project_root": tmp_path, "config": {}, "log": None, "console": None, "session_id": "test"}
    (tmp_path / "state").mkdir()
    PLUGIN.run(ctx)
    assert (tmp_path / "state" / "hello.txt").is_file()
