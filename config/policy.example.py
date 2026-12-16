"""Your own rules for the TokenQuest translator (optional).

To use it: copy this file to ~/.claude-free/policy.py and change it. The translator reads it again whenever
the file changes (no restart). If it has a mistake, the error is written to ~/.claude-free/policy.log and the
request goes on as if the file were not there, so it can never break TokenQuest. Delete the file to stop.

before_request(ctx) runs for every request, after TokenQuest has chosen a model:
    ctx.requested_model   what Claude Code asked for: "auto", "auto-fast", "auto-agent" or a model's name
    ctx.model             the model TokenQuest chose (for "auto": see `claude-free-usage` for the names)
    ctx.job               main, fix, vision, long, write, fast, check, agent or explore ("" if not auto)
    ctx.offline           True for the offline models (local-...)
    ctx.system            the system prompt as text
    ctx.messages          the conversation (a list; change it with care)
    ctx.set_model(name)   use another model (it gets its own fallback list)
    ctx.add_context(text, at="end")   add instructions to the system prompt (at="start" to put them first)
    ctx.set_param(key, value) / ctx.get_param(key, default=None)   e.g. "max_tokens", "temperature"
    ctx.replace_text(fn)  run fn(text) -> text over every text part (system prompt and messages)
    ctx.deny(reason)      refuse the request (Claude Code shows the reason)
    ctx.log(*parts)       write a line to ~/.claude-free/policy.log

after_response(ctx) runs after every answer (or failure):
    ctx.ok, ctx.model, ctx.job, ctx.text (the answer, when not streamed), ctx.usage (token counts), ctx.log(...)

Everything below is an example: nothing is switched on until you remove the "#" in front of it.
"""


def before_request(ctx):
    # Keep the strongest coder for fixing failed tests, whatever was learned:
    # if ctx.job == "fix":
    #     ctx.set_model("munito-deepseek")

    # Never send one project's requests to a particular provider:
    # if "my-secret-project" in ctx.system and ctx.model.startswith("kilo-"):
    #     ctx.set_model("gemini-lite")

    # Shorter answers (fewer output tokens), like the "caveman" output styles:
    # if ctx.job in ("main", "fix"):
    #     ctx.add_context("Answer briefly. No summaries of what you did unless asked.")

    # Refuse requests that contain something you never want to leave this computer:
    # if "BEGIN PRIVATE KEY" in str(ctx.messages):
    #     ctx.deny("this request contains a private key")
    pass


def after_response(ctx):
    # if not ctx.ok:
    #     ctx.log("failed:", ctx.model, ctx.job)
    pass
