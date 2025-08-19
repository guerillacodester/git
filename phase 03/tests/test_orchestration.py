from host_tool.orchestration import run_pipeline

def test_pipeline_runs_minimal(tmp_path):
    proj = tmp_path / "proj2"
    proj.mkdir()
    (proj / "config.json").write_text('{"git_repo": "https://example.com/repo.git", "kernel_tag": "main"}')
    ctx = {"project_root": str(proj)}
    result = run_pipeline(ctx, ["kernel.prepare"])
    assert isinstance(result, dict)
    assert "kernel.prepare" in result
    assert "ok" in result["kernel.prepare"]
