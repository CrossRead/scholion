"""Verify an Apple Silicon release wheel with fresh and upgraded installations."""

from __future__ import annotations

import argparse
import gzip
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

from check_interfaces import cli, hashes, http_server, request


MODEL = "PGS999999"
BUILD = "GRCh38"


def write_lab_pdf(path: Path) -> None:
    stream = (
        b"BT /F1 12 Tf 50 740 Td (Specimen collected 2026-01-03) Tj "
        b"0 -18 Td (Ferritin 41 ng/mL 13 - 150) Tj ET"
    )
    objects = (
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode() + stream + b"\nendstream",
    )
    pdf = bytearray(b"%PDF-1.4\n")
    offsets = []
    for number, body in enumerate(objects, 1):
        offsets.append(len(pdf))
        pdf.extend(f"{number} 0 obj\n".encode() + body + b"\nendobj\n")
    xref_offset = len(pdf)
    pdf.extend(b"xref\n0 6\n0000000000 65535 f \n")
    for offset in offsets:
        pdf.extend(f"{offset:010d} 00000 n \n".encode())
    pdf.extend(f"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode())
    path.write_bytes(pdf)


def scoring_fixture(root: Path) -> tuple[Path, Path]:
    # Invent both the genotype calls and the weights for a reproducible check.
    vcf = root / "synthetic-score.vcf"
    vcf.write_text(
        "##fileformat=VCFv4.2\n##reference=GRCh38\n##source=SYNTHETIC release fixture\n"
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">\n'
        "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tSYNTHETIC\n"
        "1\t101\t.\tA\tG\t.\tPASS\t.\tGT\t0/1\n"
        "1\t102\t.\tC\tT\t.\tPASS\t.\tGT\t1/1\n"
        "1\t103\t.\tT\tG\t.\tPASS\t.\tGT\t0/0\n",
        encoding="utf-8",
    )
    model = root / "synthetic-weights.txt.gz"
    with gzip.open(model, "wt", encoding="utf-8") as handle:
        handle.write(
            f"#pgs_id={MODEL}\n#HmPOS_build={BUILD}\n"
            "hm_chr\thm_pos\teffect_allele\tother_allele\teffect_weight\n"
            "1\t101\tG\tA\t0.5\n"
            "1\t102\tT\tC\t0.25\n"
            "1\t103\tG\tT\t1.0\n"
        )
    return vcf, model


def probe(version: str) -> None:
    import scholion

    assert Path(scholion.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), (
        "Scholion must load from the installed wheel"
    )
    assert scholion.__version__ == version, scholion.__version__
    env = os.environ.copy()
    root = Path(env["SCHOLION_REPO_DIR"])
    forms = root / "forms"
    forms.mkdir()
    write_lab_pdf(forms / "synthetic-ferritin.pdf")
    cli(("init",), env)
    imported = cli(("ingest-labs", str(forms)), env)
    assert imported["points_added"] == 1, imported
    with http_server() as base:
        status, labs = request(base, "/api/labs")
        ferritin, = [marker for marker in labs["markers"] if marker["key"] == "ferritin"]
        series = ferritin["series"]
        assert status == 200 and len(series) == 1 and series[0]["value"] == 41, labs
    print("Clean wheel, PDF import and local web API passed", flush=True)

    vcf, model = scoring_fixture(root)
    assert not Path(env["UV_CACHE_DIR"]).exists(), "The PGS dependency cache must start empty"
    os.environ.pop("SCHOLION_OFFLINE")
    from scholion import prs
    from scholion.pgs_scoring import ScoringVCF

    scorer = prs._MCP()
    try:
        normalized = scorer.call("normalize_vcf", {"vcf_path": str(vcf), "genome_build": BUILD})
        parquet = prs._extract_path(normalized)
        assert parquet and Path(parquet).stat().st_size > 0, normalized
    finally:
        scorer.close()
    source = ScoringVCF(vcf)
    try:
        result = source.score(model, BUILD, expected_id=MODEL)
    finally:
        source.close()
    assert result["variants_matched"] == result["variants_total"] == 3, result
    assert math.isclose(result["score"], 1.0, abs_tol=1e-10), result
    print("Cold uvx launch, VCF normalization and PGS calculation passed (3/3 synthetic calls)", flush=True)


def check_release(wheel: Path) -> None:
    assert sys.platform == "darwin" and platform.machine() == "arm64", platform.platform()
    version = wheel.name.split("-")[1]
    script = Path(__file__).resolve()
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("SCHOLION_", "PRS_", "UV_", "PIP_", "PYTHON"))}
    with tempfile.TemporaryDirectory(prefix="scholion-apple-silicon-") as directory:
        work = Path(directory).resolve()
        env.update(UV_CACHE_DIR=str(work / "uv-cache"), UV_PYTHON=sys.executable,
                   UV_NO_BUILD="1", UV_NO_CONFIG="1", PIP_CONFIG_FILE=os.devnull,
                   PIP_DISABLE_PIP_VERSION_CHECK="1")

        def run(*args, environment=env, capture=False):
            return subprocess.run(args, cwd=work, env=environment, check=True,
                                  text=True, capture_output=capture, timeout=660)

        def make_venv(name: str) -> str:
            run(sys.executable, "-m", "venv", str(work / name))
            return str(work / name / "bin" / "python")

        def install(python: str, package: str) -> None:
            run(python, "-m", "pip", "install", "--no-cache-dir", "--only-binary=:all:",
                "--upgrade", package)

        def profile_env(name: str) -> dict[str, str]:
            root = work / name
            root.mkdir()
            return dict(env, SCHOLION_REPO_DIR=str(root), SCHOLION_PROFILE_DIR=str(root / "profile"),
                        SCHOLION_GENOME_DIR=str(root / "genome"),
                        SCHOLION_GENOME_VCF=str(root / "missing.vcf"), SCHOLION_OFFLINE="1",
                        SCHOLION_WORKSTATION=str(root / "workstation.json"),
                        PRS_MCP_CACHE_DIR=str(root / "pgs-cache"), XDG_CACHE_HOME=str(root / "cache"))

        fresh = make_venv("fresh")
        install(fresh, str(wheel))
        run(fresh, str(script), "--probe", version, environment=profile_env("fresh-data"))

        upgrade = make_venv("upgrade")
        install(upgrade, f"scholion<{version}")
        previous = run(upgrade, "-c", "import scholion; print(scholion.__version__)",
                       capture=True).stdout.strip()
        upgrade_env = profile_env("upgrade-data")
        command = (upgrade, "-m", "scholion")
        run(*command, "init", "--json", environment=upgrade_env)
        run(*command, "add-lab", "Ferritin", "2026-01-03", "41", "--unit", "ng/mL",
            "--json", environment=upgrade_env)
        profile = Path(upgrade_env["SCHOLION_PROFILE_DIR"])
        before = hashes(profile)
        assert "labs.json" in before, before
        install(upgrade, str(wheel))
        checked = run(*command, "version", "--json", environment=upgrade_env, capture=True)
        assert json.loads(checked.stdout)["installed"] == version, checked.stdout
        run(*command, "labs", "--json", environment=upgrade_env, capture=True)
        assert hashes(profile) == before, "The upgrade changed the synthetic profile"
        print(f"Upgrade from PyPI {previous} to wheel {version} preserved the profile")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--wheel", type=Path)
    choice.add_argument("--probe", metavar="VERSION", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.wheel:
        check_release(args.wheel.resolve(strict=True))
    else:
        probe(args.probe)


if __name__ == "__main__":
    main()
