class Orchestrator:
    def __init__(self, plugins):
        self.plugins = plugins

    def run_all(self, ctx):
        for p in self.plugins:
            p.run(ctx)
