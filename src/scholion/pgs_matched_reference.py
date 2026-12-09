"""Reconstruct the frozen public 1000 Genomes male EUR matrix in the local cache.

The package carries public identifiers and checksums. No participant genotypes,
PGS weights or private mask are distributed or sent to the reference hosts.
"""
import csv
import gzip
import hashlib
import io
import json
import re
import shutil
import tarfile
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

from . import net

MODEL = "PGS000319"
MODEL_HASH = "03bac1fe219938828eae0a1598c2f6d39600b5cd71c71a1a44c3b3f519ce9934"
ARCHIVE_HASH = "18383e998035521270d158b0aa4e546d269fc938f6e8490ff6916b644330f5df"
MATRIX_HASH = "b9bcf65a637a3401b33bc438f736405dbb2e8379728b4644ab5b988d96e89a14"
N, ROWS = 233, 4092
GROUPS = ("CEU", "FIN", "GBR", "IBS", "TSI")
EXTRAS = ("rs1052053", "rs59844791", "rs2025613")
ARCHIVE = "https://zenodo.org/records/8292725/files/1000G_Phase3_plinkfiles.tgz"
PANEL = ("https://1000genomes.s3.amazonaws.com/release/20130502/"
         "integrated_call_samples_v3.20130502.ALL.panel")


def decode_model(raw):
    with gzip.open(io.BytesIO(raw), "rt", encoding="utf-8") as f:
        return list(csv.DictReader((line for line in f if not line.startswith("#")), delimiter="\t"))


def _download(url, path, limit):
    if net.offline():
        raise OSError("Public reference unavailable offline")
    request = Request(url, headers={"User-Agent": "Scholion", "Accept": "*/*"})
    with urlopen(request, timeout=60) as response, path.open("wb") as target:
        for chunk in iter(lambda: response.read(1024 * 1024), b""):
            if target.tell() + len(chunk) > limit:
                raise ValueError("Reference download exceeds size limit")
            target.write(chunk)


def _unpack(archive, target):
    digest = hashlib.sha256()
    with archive.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != ARCHIVE_HASH:
        raise ValueError("Reference archive changed")
    with tarfile.open(archive, "r|gz") as t:
        for m in t:
            if m.isfile() and re.fullmatch(r"1000G_EUR_Phase3_plink/1000G\.EUR\.QC\.(?:[1-9]|1\d|2[0-2])\.(?:bed|bim|fam)", m.name):
                with (target / Path(m.name).name).open("wb") as out:
                    stream = t.extractfile(m)
                    if stream is None:
                        raise ValueError("Missing PLINK member")
                    shutil.copyfileobj(stream, out)


def build(rows, plink, panel, extra):
    """Groups followed by one effect-dose byte per public sample and score row."""
    with panel.open(encoding="utf-8") as f:
        people = {r["sample"]: r for r in csv.DictReader(f, delimiter="\t")}
    ids = (plink / "1000G.EUR.QC.1.fam").read_text(encoding="utf-8").splitlines()
    names = [line.split()[1] for line in ids]
    male = [i for i, name in enumerate(names) if people[name]["gender"] == "male"
            and people[name]["super_pop"] == "EUR"]
    if len(male) != N or len(rows) != ROWS:
        raise ValueError("Unexpected public cohort or model size")
    groups = bytes(GROUPS.index(people[names[i]]["pop"]) for i in male)
    matrix = bytearray(groups) + bytearray([255]) * (N * ROWS)
    width = (len(names) + 3) // 4
    for chrom in sorted({r["chr_name"] for r in rows}, key=int):
        prefix = "1000G.EUR.QC." + chrom
        if [line.split()[1] for line in (plink / (prefix + ".fam")).read_text(encoding="utf-8").splitlines()] != names:
            raise ValueError("Reference samples changed order")
        block = [(i, r) for i, r in enumerate(rows, 1) if r["chr_name"] == chrom]
        wanted = {(r["rsID"], r["chr_position"]) for _, r in block if r["rsID"] not in EXTRAS}
        found = {}
        with (plink / (prefix + ".bim")).open(encoding="utf-8") as f:
            for index, line in enumerate(f):
                _, rs, _, pos, a1, a2 = line.split()
                if (rs, pos) in wanted:
                    if (rs, pos) in found:
                        raise ValueError("Ambiguous PLINK row")
                    found[rs, pos] = (index, a1, a2)
        with (plink / (prefix + ".bed")).open("rb") as bed:
            if bed.read(3) != b"\x6c\x1b\x01":
                raise ValueError("Unsupported PLINK layout")
            for i, r in block:
                effect = r["effect_allele"]
                if r["rsID"] in EXTRAS:
                    calls = extra[r["rsID"]]
                    dose = []
                    for j in male:
                        alleles = calls[names[j]].split("|")
                        if len(alleles) != 2 or not set(alleles) <= {effect, r["hm_inferOtherAllele"]}:
                            raise ValueError("Incomplete public genotype")
                        dose.append(alleles.count(effect))
                else:
                    index, a1, a2 = found[r["rsID"], r["chr_position"]]
                    if effect not in (a1, a2):
                        raise ValueError("Public effect allele mismatch")
                    bed.seek(3 + width * index)
                    packed = bed.read(width)
                    dose = [(2, -1, 1, 0)[(packed[j // 4] >> (2 * (j % 4))) & 3] for j in male]
                    if effect == a2:
                        dose = [2 - d for d in dose]
                matrix[i*N:(i+1)*N] = bytes(dose)
    return bytes(matrix)


def extra_calls(path):
    records = json.loads(path.read_bytes())["genotypes"]
    return {r["sample"].split(":")[-1]: r["genotype"] for r in records
            if r["sample"].startswith("1000GENOMES:phase_3:")}


def load(cache, rows):
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / (MODEL + "-eur-male-v1.bin")
    if target.is_file() and target.stat().st_size == (ROWS + 1) * N:
        data = target.read_bytes()
        if hashlib.sha256(data).hexdigest() == MATRIX_HASH:
            return data
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        work = Path(tmp)
        _download(PANEL, work / "panel", 1_000_000)
        extras = {}
        for rs in EXTRAS:
            _download(f"https://rest.ensembl.org/variation/human/{rs}?genotypes=1;content-type=application/json",
                      work / rs, 25_000_000)
            extras[rs] = extra_calls(work / rs)
        _download(ARCHIVE, work / "public.tgz", 300_000_000)
        _unpack(work / "public.tgz", work)
        data = build(rows, work, work / "panel", extras)
        if hashlib.sha256(data).hexdigest() != MATRIX_HASH:
            raise ValueError("Reference genotypes or cohort changed")
        candidate = work / "reference.bin"
        candidate.write_bytes(data)
        candidate.replace(target)
        return data
