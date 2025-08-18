from datetime import datetime

class HelloWorldPlugin:
    name = "hello.world"

    def run(self, ctx):
        target = ctx["project_root"] / "state" / "hello.txt"
        target.write_text(f"Hello from session {ctx['session_id']} at {datetime.now()}\n")

        # Be tolerant if console/logger are not provided (unit tests may pass None)
        console = ctx.get("console")
        log = ctx.get("log")

        if console is not None:
            console.print(f"[green]Hello World plugin wrote {target}[/green]")
        if log is not None:
            log.info(f"HelloWorld plugin created {target}")

PLUGIN = HelloWorldPlugin()
