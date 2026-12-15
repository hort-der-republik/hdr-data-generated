import json
from pathlib import Path
from urllib.request import urlopen
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from acdh_tei_pyutils.tei import TeiReader
import requests

ENTITIES_URL = "https://raw.githubusercontent.com/hort-der-republik/hdr-entities/refs/heads/main/json_dumps/facs.json"

OUT_DIR = Path("data") / "editions"
TMP_DIR = Path("tmp")
INPUT_DIR = TMP_DIR / "hdr-data-raw-main" / "tei"
FACS_FILE = TMP_DIR / "facs.json"

OUT_DIR.mkdir(parents=True, exist_ok=True)
TMP_DIR.mkdir(exist_ok=True)

env = Environment(
    loader=FileSystemLoader("src/templates"),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
)
template = env.get_template("tei_header.xml")


facs_data = requests.get(ENTITIES_URL).json()
with open(FACS_FILE, "w", encoding="utf-8") as fp:
    json.dump(facs_data, fp, ensure_ascii=False)

for facs_id, facs_info in facs_data.items():
    # Use idno for temporary filenames (current approach)
    idno = facs_info.get("idno", "")
    idno_stripped = idno.lstrip("0") or "0"
    hdr_id = facs_info.get("hdr_id", "")
    xml_files = list(INPUT_DIR.glob(f"*_{idno_stripped}.xml"))
    output_filename = f"{hdr_id}.xml"

    # Later: Use hdr_id for final filenames

    # xml_files = list(INPUT_DIR.glob(f"{hdr_id}.xml"))
    # output_filename = f"{hdr_id}.xml"

    if not xml_files:
        continue

    tei_file_path = xml_files[0]
    output_file = OUT_DIR / output_filename

    header_xml = template.render(facs_info)
    header_doc = TeiReader(header_xml)
    header_node = header_doc.any_xpath("./tei:teiHeader")[0]

    doc = TeiReader(str(tei_file_path))

    for old_header in doc.any_xpath(".//tei:teiHeader"):
        old_header.getparent().remove(old_header)

    doc.tree.getroot().insert(0, header_node)
    doc.tree_to_file(str(output_file))
    print(f"Processed: {output_filename}")
