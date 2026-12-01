"""Local CRAM decoding with the caller's indexed reference and HTS tools."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .i18n import t as _t


def indexes(alignment):
    path = Path(alignment)
    if path.suffix.lower() == ".cram":
        return (Path(str(path) + ".crai"), path.with_suffix(".crai"))
    return (Path(str(path) + ".bai"), path.with_suffix(".bai"), Path(str(path) + ".csi"))


def available():
    if shutil.which("samtools"):
        return True
    try:
        import pysam
    except ImportError:
        return False
    return callable(getattr(pysam, "view", None))


def _run(command, args):
    executable = shutil.which("samtools")
    if executable:
        result = subprocess.run([executable, command, *args], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        if result.returncode:
            raise ValueError(_t("alignment.cram_unreadable"))
        return result.stdout
    try:
        import pysam
    except ImportError as exc:
        raise ValueError(_t("alignment.cram_tools")) from exc
    try:
        return getattr(pysam, command)(*args)
    except pysam.SamtoolsError as exc:
        raise ValueError(_t("alignment.cram_unreadable")) from exc


def reference_lengths(path):
    lengths = {}
    for line in _run("view", ["-H", str(path)]).splitlines():
        if line.startswith("@SQ\t"):
            tags = dict(field.split(":", 1) for field in line.split("\t")[1:])
            lengths[tags["SN"]] = int(tags["LN"])
    if not lengths:
        raise ValueError(_t("alignment.cram_unreadable"))
    return lengths


def depth(path, name, begin, end, min_mapq, reference):
    if reference is None or not Path(str(reference) + ".fai").is_file():
        raise ValueError(_t("recompute.why.no_reference"))
    if not any(index.is_file() for index in indexes(path)):
        raise ValueError(_t("recompute.why.no_index"))
    region = f"{name}:{begin}-{end}"
    rows = _run("depth", ["--reference", str(reference), "-Q", str(min_mapq), "-r", region, str(path)])
    values = [0] * (end - begin + 1)
    for row in rows.splitlines():
        contig, pos, count = row.split("\t")
        offset = int(pos) - begin
        if contig != name or not 0 <= offset < len(values):
            raise ValueError(_t("alignment.cram_unreadable"))
        values[offset] = int(count)
    return values
