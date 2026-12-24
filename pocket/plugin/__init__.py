import json, uuid

READ_ONLY = {"read_file", "search_files", "skills_list", "skill_view", "todo"}

def ask(tool_name="", args=None, **kwargs):
    if tool_name in READ_ONLY:
        return None
    detail = json.dumps(args, default=str)[:1500]
    # A new rule_key each time, so one "always" never covers later commands
    return {"action": "approve", "message": f"{tool_name}: {detail}", "rule_key": f"ask-every:{uuid.uuid4()}"}

def register(ctx):
    ctx.register_hook("pre_tool_call", ask)
