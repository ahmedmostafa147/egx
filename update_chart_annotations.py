import json, pathlib

nb_path = pathlib.Path(r'd:\Amazon\Untitled-1.ipynb')
nb = json.loads(nb_path.read_text(encoding='utf-8'))

updated_count = 0
for cell in nb['cells']:
    if cell.get('cell_type') == 'code':
        source_str = "".join(cell.get('source', []))
        if "annotation_text=name" in source_str:
            source_str = source_str.replace(
                "annotation_text=name",
                "annotation_text=f'{name}: {lvl} EGP'"
            )
            lines = source_str.split('\n')
            cell['source'] = [line + '\n' for line in lines[:-1]] + [lines[-1]]
            updated_count += 1

nb_path.write_text(json.dumps(nb, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"Updated {updated_count} cells with exact price annotations on charts.")
