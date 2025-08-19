from host_tool import scaffold

def test_scaffold_structure(tmp_path):
    proj = tmp_path / "proj1"
    scaffold.create_project(proj, "demo", "v1.0", "https://example.com/repo.git")
    assert (proj / "config.json").exists()
    assert (proj / "workspace").is_dir()
    assert (proj / "state").is_dir()
    cfg = (proj / "config.json").read_text()
    assert "demo" in cfg
    assert "https://example.com/repo.git" in cfg
