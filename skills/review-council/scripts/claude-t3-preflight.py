#!/usr/bin/env python3
"""Check that a T3 Code Claude child would run on the subscription with Opus or Fable helpers.

The provider instance may set only the two helper-model pins. Anything else
could point the child at a configuration this check cannot see, so the
caller's own `claude auth status` would no longer describe the child.

Prints one JSON object and exits non-zero when the T3 path must not be used.
It prints variable names only, never values, except helper-model pins that
pass validation. Error messages never include file paths.
"""

import json
import os
import pathlib
import re
import subprocess
import sys

HELPER_PINS = ("ANTHROPIC_DEFAULT_HAIKU_MODEL", "ANTHROPIC_SMALL_FAST_MODEL")
ALLOWED_MODEL = re.compile(r"claude-(opus|fable)-[a-z0-9.-]+")
FORBIDDEN = {
    "ANTHROPIC_API_KEY",
    "ANTHROPIC_AUTH_TOKEN",
    "ANTHROPIC_BASE_URL",
    "CLAUDE_CONFIG_DIR",
    "CLAUDE_CODE_SUBAGENT_MODEL",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_VERTEX",
    "CLAUDE_CODE_USE_FOUNDRY",
}


class SettingsError(Exception):
    pass


def load_json(path):
    try:
        return json.loads(path.read_text())
    except OSError as e:
        raise SettingsError(e.strerror or type(e).__name__) from e
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise SettingsError("not valid JSON") from e


def mapping(value, what):
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise SettingsError(f"{what} is not an object")
    return value


def instance_environment(t3_home, instance):
    settings = mapping(load_json(t3_home / "userdata" / "settings.json"), "the settings file")
    instances = mapping(settings.get("providerInstances"), "providerInstances")
    entry = mapping(instances.get(instance), f"provider instance '{instance}'")
    entries = entry.get("environment") or []
    if not isinstance(entries, list):
        raise SettingsError(f"provider instance '{instance}' environment is not a list")
    env = {}
    for e in entries:
        if not isinstance(e, dict) or not isinstance(e.get("name"), str):
            raise SettingsError(f"provider instance '{instance}' has a malformed environment entry")
        env[e["name"]] = e.get("value")
    return env


def user_settings():
    path = pathlib.Path.home() / ".claude" / "settings.json"
    if not path.is_file():
        return {}
    return mapping(load_json(path), "~/.claude/settings.json")


def valid_pin(value):
    return isinstance(value, str) and ALLOWED_MODEL.fullmatch(value) is not None


def auth_status(env):
    try:
        p = subprocess.run(
            ["claude", "auth", "status", "--json"],
            check=False,
            capture_output=True,
            text=True,
            timeout=60,
            stdin=subprocess.DEVNULL,
            env={**os.environ, **env},
        )
    except OSError as e:
        return None, f"cannot run `claude auth status`: {e.strerror or type(e).__name__}"
    except subprocess.TimeoutExpired:
        return None, "`claude auth status` timed out"
    if p.returncode != 0:
        return None, f"`claude auth status` exited {p.returncode}"
    try:
        status = json.loads(p.stdout)
    except json.JSONDecodeError:
        return None, "`claude auth status` returned no JSON"
    if not isinstance(status, dict):
        return None, "`claude auth status` returned an unexpected shape"
    return status, None


def main():
    instance = sys.argv[1] if len(sys.argv) > 1 else "claudeAgent"
    t3_home = pathlib.Path(os.environ.get("T3CODE_HOME") or pathlib.Path.home() / ".t3")
    problems = []

    try:
        env = instance_environment(t3_home, instance)
    except SettingsError as e:
        env = {}
        problems.append(f"cannot read T3 Code settings: {e}")

    for name in HELPER_PINS:
        if not valid_pin(env.get(name)):
            problems.append(f"T3 provider instance '{instance}' does not pin {name} to an Opus or Fable model")

    for name in sorted(set(env) - set(HELPER_PINS)):
        problems.append(f"T3 provider instance '{instance}' sets {name}; only the helper-model pins are allowed")

    try:
        settings = user_settings()
    except SettingsError as e:
        settings = {}
        problems.append(f"cannot read ~/.claude/settings.json: {e}")
    if "apiKeyHelper" in settings:
        problems.append("~/.claude/settings.json defines apiKeyHelper")
    settings_env = settings.get("env")
    if not isinstance(settings_env, dict):
        settings_env = {}

    for source, names in (
        ("~/.claude/settings.json env", settings_env),
        ("this process's environment", os.environ),
    ):
        for name in sorted(FORBIDDEN & set(names)):
            problems.append(f"{source} sets {name}")

    # Only validated pins reach the subprocess: a rejected override such as PATH
    # must not choose which `claude` binary runs.
    pins = {name: env[name] for name in HELPER_PINS if valid_pin(env.get(name))}
    status, error = auth_status(pins)
    if error or status is None:
        problems.append(error or "cannot read Claude auth status")
    elif not (
        status.get("loggedIn") is True
        and status.get("authMethod") == "claude.ai"
        and status.get("apiProvider") == "firstParty"
    ):
        problems.append("Claude is not signed in with a claude.ai subscription (first party)")

    print(
        json.dumps(
            {
                "ok": not problems,
                "instance": instance,
                "helper_models": {name: pins.get(name) for name in HELPER_PINS},
                "problems": problems,
            },
            indent=2,
        )
    )
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
