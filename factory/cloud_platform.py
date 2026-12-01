"""Offline environment factory. Inputs are strict JSON (also valid YAML).
No cloud SDK, credentials, apply, destroy or GitHub mutations.
"""
import argparse
import ipaddress
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / "factory/schemas/cloud-environment-v1alpha1.json"

def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result

def read(path):
    return json.loads(Path(path).read_text(), object_pairs_hook=unique_pairs)

def check_schema(value, schema, path="$"):
    # Only keywords used by this versioned schema are supported.
    supported = {"$schema", "title", "type", "additionalProperties", "required", "properties", "const", "enum", "pattern"}
    if set(schema) - supported:
        raise ValueError("Unsupported schema keyword")
    if "const" in schema and (type(value) != type(schema["const"]) or value != schema["const"]):
        raise ValueError(path + ": unexpected constant")
    if "enum" in schema and not any(type(value) is type(x) and value == x for x in schema["enum"]):
        raise ValueError(path + ": unexpected enum value")
    if schema.get("type") == "string" and not isinstance(value, str):
        raise ValueError(path + ": expected string")
    if "pattern" in schema and (not isinstance(value, str) or not re.fullmatch(schema["pattern"], value)):
        raise ValueError(path + ": invalid string")
    if schema.get("type") == "object":
        if not isinstance(value, dict):
            raise ValueError(path + ": expected object")
        props = schema["properties"]
        if set(schema["required"]) - set(value) or set(value) - set(props):
            raise ValueError(path + ": missing or unexpected fields")
        for key, item in value.items():
            check_schema(item, props[key], path + "." + key)

def validate(spec):
    check_schema(spec, read(SCHEMA))
    net = ipaddress.IPv4Network(spec["spec"]["networking"]["vpc_cidr"], strict=True)
    private = [ipaddress.IPv4Network(x) for x in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")]
    if not any(net.subnet_of(block) for block in private) or not 16 <= net.prefixlen <= 24:
        raise ValueError("Require RFC1918 IPv4 VPC CIDR /16 through /24")
    count = spec["spec"]["networking"]["availability_zone_count"]
    if 2 ** (28 - net.prefixlen) < count:
        raise ValueError("CIDR too small")
    return net

def validate_inventory(items):
    names, networks = set(), []
    for item in items:
        net = validate(item)
        name = item["metadata"]["name"]
        if name in names:
            raise ValueError("Duplicate environment name: " + name)
        if any(net.overlaps(other) for other in networks):
            raise ValueError("Overlapping VPC CIDR: " + str(net))
        names.add(name)
        networks.append(net)

def render(item):
    net = validate(item)
    m, s = item["metadata"], item["spec"]
    name, region, account = m["name"], s["region"], s["account_id"]
    prefix = min(28, max(24, net.prefixlen + 2))
    subnet_list = list(net.subnets(new_prefix=prefix))[:s["networking"]["availability_zone_count"]]
    subnets = {region + chr(97 + i): str(subnet) for i, subnet in enumerate(subnet_list)}
    return {
        "terraform": {"required_version": ">= 1.10.0, < 2.0.0",
                      "required_providers": {"aws": {"source": "hashicorp/aws", "version": "~> 6.0"}},
                      "backend": {"s3": {"key": f"aws/{account}/{region}/{name}/sandbox/terraform.tfstate",
                                         "encrypt": True, "use_lockfile": True}}},
        "provider": {"aws": {"region": region, "allowed_account_ids": [account]}},
        "module": {"sandbox": {"source": "../../../../blueprints/aws/sandbox", "name": name,
                                "vpc_cidr": str(net), "private_subnets": subnets,
                                "tags": {"Owner": m["owner"], "Environment": "sandbox",
                                         "CostCenter": m["cost_center"], "ManagedBy": "Terraform"}}},
        "output": {"vpc_id": {"value": "${module.sandbox.vpc_id}", "description": "VPC ID."},
                   "bucket_id": {"value": "${module.sandbox.bucket_id}", "description": "Private bucket ID."}}}

def destination(item):
    return ROOT / "environments/aws/sandbox" / item["metadata"]["name"] / "main.tf.json"

def inventory():
    return [read(p) for p in sorted((ROOT / "inventory/examples").glob("*.json"))]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["validate", "generate", "check", "status"])
    parser.add_argument("spec", nargs="?")
    args = parser.parse_args()
    items = inventory()
    validate_inventory(items)
    if args.command in ("validate", "generate"):
        if not args.spec:
            parser.error("spec required")
        item = read(args.spec)
        validate_inventory([x for x in items if x != item] + [item])
        if args.command == "generate":
            # Do not overwrite reviewed files: output a proposal to stdout.
            print(json.dumps(render(item), indent=2))
        else:
            print("Valid environment specification")
    elif args.command == "check":
        expected = {destination(x) for x in items}
        actual = set((ROOT / "environments/aws/sandbox").glob("*/main.tf.json"))
        if expected != actual:
            raise ValueError("Generated root inventory mismatch")
        for item in items:
            if read(destination(item)) != render(item):
                raise ValueError("Generated configuration drift: " + str(destination(item)))
        print(f"Verified {len(items)} generated roots")
    else:
        for item in items:
            print(item["metadata"]["name"] + ": example configuration only; deployment not verified")

if __name__ == "__main__":
    main()
