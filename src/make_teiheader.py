import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
from acdh_tei_pyutils.tei import TeiReader

OUT_DIR = Path("data") / "editions"
INPUT_DIR = Path("..") / "hdr-page2tei-playground" / "tei"
ENTITIES_DIR = Path("..") / "hdr-entities" / "json_dumps"

OUT_DIR.mkdir(parents=True, exist_ok=True)

env = Environment(loader=FileSystemLoader("src/templates"))
template = env.get_template("tei_header.xml")

with open(ENTITIES_DIR / "facs.json", "r", encoding="utf-8") as fp:
    facs_data = json.load(fp)

for facs_id, facs_info in facs_data.items():
    # Option 1: Use idno for temporary filenames (current approach)
    idno = facs_info.get("idno", "")
    xml_files = list(INPUT_DIR.glob(f"{idno}_*.xml"))
    output_filename = f"{idno}.xml"
    
    # Option 2: Use hdr_id for final filenames (uncomment to switch)
    # hdr_id = facs_info.get("hdr_id", "")
    # xml_files = list(INPUT_DIR.glob(f"{idno}_*.xml"))  # still match by idno for now
    # output_filename = f"{hdr_id}.xml"
    
    if not xml_files:
        print(f"Warning: No XML file found for idno {idno}")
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
