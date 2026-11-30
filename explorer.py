"""Explore Magento admin configuration declarations without bootstrapping Magento."""
import argparse
import csv
from pathlib import Path
import sys
import xml.etree.ElementTree as ET


def get_defaults(module):
    path = module / "etc" / "config.xml"
    defaults = {}
    if path.is_file():
        for section in ET.parse(path).getroot().findall("./default/*"):
            for group in section:
                for field in group:
                    if not len(field):
                        key = f"{section.tag}/{group.tag}/{field.tag}"
                        defaults[key] = field.text or ""
    return defaults


def visible_scopes(nodes):
    scopes = []
    for label, attribute in (
        ("default", "showInDefault"),
        ("website", "showInWebsite"),
        ("store", "showInStore"),
    ):
        if all(node.get(attribute) in {"1", "true"} for node in nodes):
            scopes.append(label)
    return ",".join(scopes)


def read_group(group, section_id, parents, defaults, source):
    group_id = group.attrib["id"]
    lineage = (*parents, group)
    for field in group.findall("field"):
        declaration = "/".join((section_id, *(node.attrib["id"] for node in lineage[1:]), field.attrib["id"]))
        path = field.findtext("config_path") or declaration
        yield {
            "path": path,
            "label": field.findtext("label", field.attrib["id"]),
            "scopes": visible_scopes((*lineage, field)),
            "module_default": defaults.get(path, ""),
            "source": source,
        }
    for child in group.findall("group"):
        yield from read_group(child, section_id, lineage, defaults, source)


def scan(root):
    for path in sorted(root.rglob("etc/adminhtml/system.xml")):
        module = path.parents[2]
        source = path.relative_to(root).as_posix()
        try:
            defaults = get_defaults(module)
            for section in ET.parse(path).getroot().findall("./system/section"):
                for group in section.findall("group"):
                    yield from read_group(group, section.attrib["id"], (section,), defaults, source)
        except (ET.ParseError, OSError, KeyError) as error:
            raise ValueError(f"{source}: {error}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Module directory or parent directory containing modules")
    parser.add_argument("--search", default="", help="Case-insensitive match against the setting path or label")
    args = parser.parse_args()
    if not args.root.is_dir():
        parser.error(f"directory does not exist: {args.root}")
    try:
        rows = list(scan(args.root))
    except ValueError as error:
        parser.error(str(error))
    query = args.search.casefold()
    writer = csv.DictWriter(sys.stdout, fieldnames=["path", "label", "scopes", "module_default", "source"])
    writer.writeheader()
    for row in rows:
        if query in row["path"].casefold() or query in row["label"].casefold():
            writer.writerow(row)


if __name__ == "__main__":
    main()
