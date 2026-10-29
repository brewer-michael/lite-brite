#!/usr/bin/env python3
"""Pack the enclosure STLs into a multi-plate 3MF project for Orca / Flash Studio.

Four plates on a 220 x 220 bed (Flashforge Adventurer 5M Pro, origin at the bed
centre), one pair of halves per plate, each half already in print orientation
(see enclosure/lite_brite_enclosure.scad). Per-object settings: 3 walls, 20 %
infill, no supports, no brim (a brim fuses into the laps, dovetails and notches). Printer, filament and
process settings are the slicer's own system presets, flattened from its
profile folder into the project (Flash Studio drops the plate layout from a
project without them):

    printer  Flashforge Adventurer 5M Pro 0.4 Nozzle
    process  0.20mm Standard @Flashforge AD5M Pro 0.4 Nozzle
    filament Flashforge HS PETG       (LB_FILAMENT to change)

    python3 tools/make_print_3mf.py [out.3mf]
"""
import json, os, pathlib, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
STL = ROOT / "enclosure" / "stl"
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "enclosure" / "lite_brite_ad5m.3mf"

BED = 220.0
STRIDE = BED * 1.2          # Orca lays plates out BED * (1 + 1/5) apart

PLATES = [
    ("Bezel", ["bezel_left", "bezel_right"], False),
    ("Shell", ["shell_left", "shell_right"], False),
    ("Grid", ["grid_left", "grid_right"], False),
    ("Backplate", ["backplate_left", "backplate_right"], False),
    ("Grid right reprint", ["grid_right"], False),   # plate 3 printed this half upside down
]
GAP = 8.0                   # between the two halves on a plate

PROFILES = pathlib.Path(os.environ.get("LB_PROFILES", "C:/Program Files/Flashforge/Orca-Flashforge/resources/profiles"))
PRINTER = "Flashforge Adventurer 5M Pro 0.4 Nozzle"
PROCESS = "0.20mm Standard @Flashforge AD5M Pro 0.4 Nozzle"
FILAMENT = os.environ.get("LB_FILAMENT", "Flashforge HS PETG")
FILAMENT_COLOUR = "#C62828"     # red, the spool this sign is printed in
BED_TYPE = "Textured PEI Plate"


def profile_index():
    """name -> existing profile files, across the installed vendors."""
    idx = {}
    for vendor in sorted(PROFILES.glob("*.json")):
        try:
            v = json.loads(vendor.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        for sect in ("machine_list", "process_list", "filament_list"):
            for e in v.get(sect, []):
                f = PROFILES / vendor.stem / e["sub_path"]
                if f.exists():
                    idx.setdefault(e["name"], []).append(f)
    return idx


def flatten(name, idx, vendor="Flashforge"):
    """A system preset with its inherits chain applied, parent first; parents are
    looked up in the same vendor first, since common names repeat across vendors."""
    files = idx.get(name)
    if not files:
        sys.exit(f"preset not found in {PROFILES}: {name}")
    f = next((x for x in files if x.parent.parent.name == vendor), files[0])
    d = json.loads(f.read_text(encoding="utf-8"))
    out = flatten(d["inherits"], idx, f.parent.parent.name) if d.get("inherits") else {}
    out.update(d)
    return out


DROP = {"name", "inherits", "from", "type", "instantiation", "setting_id", "description", "renamed_from",
        "compatible_printers", "compatible_printers_condition", "compatible_prints", "compatible_prints_condition"}


def project_settings():
    idx = profile_index()
    machine, process, filament = (flatten(n, idx) for n in (PRINTER, PROCESS, FILAMENT))
    cfg = {}
    for part in (machine, process, filament):
        cfg.update({k: v for k, v in part.items() if k not in DROP})
    cfg.update({
        "name": "project_settings", "from": "project",
        "printer_settings_id": PRINTER, "print_settings_id": PROCESS, "filament_settings_id": [FILAMENT],
        "printer_model": machine.get("printer_model", ""), "filament_colour": [FILAMENT_COLOUR],
        "curr_bed_type": BED_TYPE,
    })
    return json.dumps(cfg, indent=4, ensure_ascii=False)


def read_stl(path):
    data = path.read_bytes()
    tris = []
    if data[:5] == b"solid" and b"facet" in data[:400]:
        cur = []
        for line in data.decode(errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("vertex"):
                cur.append(tuple(float(v) for v in line.split()[1:4]))
                if len(cur) == 3:
                    tris.append(cur); cur = []
    else:
        import struct
        n = struct.unpack("<I", data[80:84])[0]
        for i in range(n):
            off = 84 + i * 50 + 12
            tris.append([struct.unpack("<fff", data[off + 12 * k: off + 12 * k + 12]) for k in range(3)])
    return tris


def mesh_xml(tris):
    """Indexed mesh, centred on its bounding box. Returns (xml, size)."""
    xs = [v[0] for t in tris for v in t]; ys = [v[1] for t in tris for v in t]; zs = [v[2] for t in tris for v in t]
    c = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, (min(zs) + max(zs)) / 2)
    size = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
    index, verts, faces = {}, [], []
    for t in tris:
        f = []
        for v in t:
            key = (round(v[0] - c[0], 5), round(v[1] - c[1], 5), round(v[2] - c[2], 5))
            if key not in index:
                index[key] = len(verts); verts.append(key)
            f.append(index[key])
        if len(set(f)) == 3:
            faces.append(f)
    vx = "".join(f'<vertex x="{x:g}" y="{y:g}" z="{z:g}"/>' for x, y, z in verts)
    fx = "".join(f'<triangle v1="{a}" v2="{b}" v3="{d}"/>' for a, b, d in faces)
    return f"<mesh><vertices>{vx}</vertices><triangles>{fx}</triangles></mesh>", size, len(faces)


def main():
    layout = PLATES
    v = len(layout) ** 0.5             # Orca: columns = round(sqrt(n)), plus one if sqrt(n) is above that
    cols = round(v) + 1 if v > round(v) else round(v)
    objects, items, settings, plates = [], [], [], []
    oid = 0
    ident = 100
    for pi, (pname, parts, brim) in enumerate(layout):
        ox = (pi % cols) * STRIDE
        oy = -(pi // cols) * STRIDE
        meshes = []
        for name in parts:
            xml, size, nf = mesh_xml(read_stl(STL / f"{name}.stl"))
            if size[0] > BED - (6 if brim else 0) or size[1] > BED:
                sys.exit(f"{name} is {size[0]:.1f} x {size[1]:.1f} mm: too big for the bed")
            meshes.append((name, xml, size, nf))
        total_h = sum(m[2][1] for m in meshes) + GAP * (len(meshes) - 1)
        if total_h > BED - 6:
            sys.exit(f"plate {pname}: {total_h:.1f} mm of parts across a {BED:.0f} mm bed")
        y = oy + total_h / 2
        instances = []
        for name, xml, size, nf in meshes:
            oid += 1; ident += 1
            cy = y - size[1] / 2
            y -= size[1] + GAP
            objects.append(f'<object id="{oid}" type="model">{xml}</object>')
            items.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {ox:g} {cy:g} {size[2] / 2:g}" printable="1"/>')
            meta = {"name": name, "extruder": "1", "wall_loops": "3", "sparse_infill_density": "20%", "enable_support": "0",
                    "brim_type": "outer_only" if brim else "no_brim", "brim_width": "3" if brim else "0"}
            m = "".join(f'<metadata key="{k}" value="{v}"/>' for k, v in meta.items())
            settings.append(f'<object id="{oid}">{m}<part id="{oid}" subtype="normal_part"><metadata key="name" value="{name}"/>'
                            f'<metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/></part></object>')
            instances.append(f'<model_instance><metadata key="object_id" value="{oid}"/><metadata key="instance_id" value="0"/>'
                             f'<metadata key="identify_id" value="{ident}"/></model_instance>')
            print(f"plate {pi + 1} {pname:10s} {name:16s} {size[0]:6.1f} x {size[1]:5.1f} x {size[2]:5.1f} mm  {nf} faces")
        plates.append(f'<plate><metadata key="plater_id" value="{pi + 1}"/><metadata key="plater_name" value="{pname}"/>'
                      f'<metadata key="locked" value="false"/>{"".join(instances)}</plate>')

    model = ('<?xml version="1.0" encoding="UTF-8"?>\n'
             '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n'
             '<metadata name="Application">BambuStudio-02.02.00.85</metadata>\n'
             '<metadata name="BambuStudio:3mfVersion">1</metadata>\n'
             '<metadata name="Title">lite-brite enclosure</metadata>\n'
             f'<resources>{"".join(objects)}</resources>\n<build>{"".join(items)}</build>\n</model>\n')
    config = '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(settings) + "\n" + "\n".join(plates) + "\n</config>\n"
    ctypes = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
              '<Default Extension="config" ContentType="text/xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            '</Relationships>')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", config)
        z.writestr("Metadata/project_settings.config", project_settings())
    print(f"wrote {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
