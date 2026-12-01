"""Fail-closed initial sandbox plan guard; not a comprehensive policy library.
Only accepts complete saved-plan JSON for the sandbox resource catalog.
Never prints plan values. Run only on a trusted runner with private plan storage.
"""
import json
import sys

KNOWN = {"aws_vpc", "aws_subnet", "aws_route_table", "aws_route_table_association",
         "aws_s3_bucket", "aws_s3_bucket_public_access_block", "aws_s3_bucket_ownership_controls",
         "aws_s3_bucket_versioning", "aws_s3_bucket_server_side_encryption_configuration",
         "aws_s3_bucket_policy"}

def violations(plan):
    if not isinstance(plan, dict) or not str(plan.get("format_version", "")).startswith("1.") or plan.get("errored") is True or plan.get("complete") is not True or not isinstance(plan.get("resource_changes"), list):
        return ["Missing complete supported plan"]
    errors = []
    for resource in plan["resource_changes"]:
        if resource.get("mode") != "managed":
            continue
        kind = resource.get("type")
        change = resource.get("change", {})
        actions = change.get("actions")
        if kind not in KNOWN or actions not in (["create"], ["update"], ["no-op"]):
            errors.append("Unsupported resource or destructive change")
            continue
        after = change.get("after")
        if not isinstance(after, dict):
            errors.append("Missing resource configuration")
            continue
        unknown = change.get("after_unknown", {})
        def require(key, expected):
            if unknown.get(key) or after.get(key) is not expected:
                errors.append(kind + ": unsafe or unknown " + key)
        if kind == "aws_subnet":
            require("map_public_ip_on_launch", False)
        if kind == "aws_s3_bucket":
            require("force_destroy", False)
        if kind == "aws_s3_bucket_public_access_block":
            for key in ("block_public_acls", "block_public_policy", "ignore_public_acls", "restrict_public_buckets"):
                require(key, True)
    return errors

if __name__ == "__main__":
    try:
        with open(sys.argv[1]) as stream:
            errors = violations(json.load(stream))
    except (ValueError, OSError, IndexError, TypeError, AttributeError):
        errors = ["Invalid plan input"]
    for error in errors:
        print(error, file=sys.stderr)
    sys.exit(bool(errors))
