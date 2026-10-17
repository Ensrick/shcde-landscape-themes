"""Catalogue existing local landscape content for Greek; never copy or edit art."""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path

IDENTITY='ensrick:greek'
def family(path):
    first=path.parts[0].lower()
    if first=='buildings':return 'building-variants-separate-migration'
    if first=='trees' or 'olive' in path.name.lower():return 'trees'
    if first in ('terrain','tile_land_macros'):return 'ground-and-elevation'
    return 'legacy-metadata'

def catalogue(source):
    source=source.resolve(strict=True)
    if not source.is_dir() or source.is_symlink() or source.is_junction():raise ValueError('Use an ordinary existing source theme directory')
    rows=[]
    for path in sorted(source.rglob('*')):
        if path.is_symlink() or path.is_junction():raise ValueError('Linked source component refused')
        if not path.is_file():continue
        relative=path.relative_to(source)
        before=path.stat()
        with path.open('rb') as stream:digest=hashlib.file_digest(stream,'sha256').hexdigest()
        after=path.stat()
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise RuntimeError('Source changed during catalogue: '+relative.as_posix())
        rows.append({'path':relative.as_posix(),'family':family(relative),'bytes':before.st_size,'sha256':digest})
    if not rows or not any(row['path']=='frames.tsv' for row in rows):raise ValueError('Expected the existing theme frames.tsv')
    return {'schema':'GreekLandscape.LocalCatalogue/1','id':IDENTITY,'label':'Greek','framework_minimum_version':'0.3.1',
            'legacy_source_id':'byzantine','state':'catalogued only; not a registered world provider',
            'created_utc':datetime.now(timezone.utc).isoformat(),'files':rows,'logical_bytes':sum(row['bytes'] for row in rows),
            'provenance':'Existing source credits and asset-specific licence restrictions remain; inventory is not distribution clearance.',
            'source_modified':False,'art_copied':False,'world_provider_ready':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-theme',required=True,type=Path);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();source=args.source_theme.resolve(strict=True);output=args.output.resolve()
    if output==source or source in output.parents:raise ValueError('Catalogue output must be outside original content')
    if output.exists():raise FileExistsError('Use a new owned catalogue file; do not overwrite evidence')
    data=catalogue(source);output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8',newline='\n') as stream:json.dump(data,stream,indent=2);stream.write('\n')
    print('GREEK_CATALOGUE_OK files='+str(len(data['files']))+' art_copied=false source_modified=false world_provider_ready=false')
if __name__=='__main__':main()
