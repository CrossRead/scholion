"""Load the shipped shared renderer alongside extracted web entry points."""
from __future__ import annotations
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
import support


def source() -> str:
    """Locate presentation helpers in their owning component before page bridges."""
    web = support.SRC / 'scholion/web'
    return '\n'.join((web / name).read_text(encoding='utf-8')
                     for name in ('gene-cards.js', 'index.html'))


def javascript() -> str:
    page = source()
    parts = ["globalThis.DISPLAY_MODE='patient';",
             'const ScholionGeneCards=require(' + json.dumps(str(support.SRC / 'scholion/web/gene-cards.js')) + ');',
             'const renderCard=ScholionGeneCards.render, getRegister=()=>DISPLAY_MODE;',
             'const cautionMechanismInCard=ScholionGeneCards.cautionMechanismInCard;']
    for name in ('geneDisplayCard', 'geneFindingCards', 'geneReferenceExtras'):
        start = page.index('function ' + name + '(')
        parts.append(page[start:page.index('\n}\n', start) + 2])
    parts.append('const genePositionCards=(...args)=>ScholionGeneCards.create({t,escape:esc,grade:levelChip,formatDate:typeof fmtDate==="function"?fmtDate:String,register:getRegister,passport:()=>"",authorNote:()=>"",clinicalBasis:()=>""}).positions(...args);')
    parts.append('const geneRegionRows=(...args)=>ScholionGeneCards.create({t,escape:esc}).regionRows(...args);')
    return '\n'.join(parts) + '\n'


def run(script: str, *, input=None, stdin=subprocess.DEVNULL, **kwargs):
    """Use a script file so Windows command length is independent of markup size."""
    with tempfile.TemporaryDirectory(prefix='scholion-card-render-') as folder:
        path = Path(folder) / 'probe.cjs'
        path.write_text(script, encoding='utf-8')
        if input is not None:
            # A seekable descriptor avoids Node's native large-pipe read path.
            # The renderer receives the identical bytes on fd 0; only transport
            # changes, so the real catalogue assertions remain intact.
            payload = Path(folder) / 'input.bin'
            data = (input.encode(kwargs.get('encoding') or 'utf-8',
                                 kwargs.get('errors') or 'strict')
                    if isinstance(input, str) else input)
            payload.write_bytes(data)
            del data, input
            with payload.open('rb') as stream:
                return subprocess.run([shutil.which('node'), str(path)],
                                      stdin=stream, **kwargs)
        return subprocess.run([shutil.which('node'), str(path)], stdin=stdin, **kwargs)
