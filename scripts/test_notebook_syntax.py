import json
import ast
import sys

sys.stdout.reconfigure(encoding='utf-8')

has_error = False
for path in ['notebooks/kaggle_whisper_llm_dual_gpu.ipynb', 'notebooks/colab_lipi_ai_service.ipynb']:
    with open(path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    print(f'Checking {path}...')
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code':
            source = ''.join(cell['source'])
            clean_lines = []
            for line in source.split('\n'):
                stripped = line.strip()
                if stripped.startswith('!') or stripped.startswith('%'):
                    clean_lines.append('# ' + line)
                else:
                    clean_lines.append(line)
            clean_source = '\n'.join(clean_lines)
            try:
                ast.parse(clean_source)
            except SyntaxError as e:
                has_error = True
                print(f'  [ERROR] SyntaxError in cell {i}: {e}')
                lines = clean_source.split('\n')
                start = max(0, e.lineno - 4)
                end = min(len(lines), e.lineno + 4)
                for lno in range(start, end):
                    print(f"    {lno+1}: {lines[lno]}")

            if 'server_code = f' in source:
                scope = {
                    'API_KEY': 'test',
                    'WHISPER_MODEL': 'turbo_q8',
                    'LLM_MODEL': 'unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit',
                    'QUANTIZATION_4BIT': True,
                    'STRIP_THINKING_TAGS': True,
                    'PORT': 8000,
                    'WHISPER_PORT': 8001,
                    'SERVICE_MODE': 'all_in_one'
                }
                exec(clean_source, scope)
                server_py = scope.get('server_code', '')
                try:
                    ast.parse(server_py)
                    print(f'  [SUCCESS] server.py generated in cell {i} is 100% valid Python syntax!')
                except SyntaxError as e:
                    has_error = True
                    print(f'  [ERROR] SyntaxError in generated server.py: {e}')

if has_error:
    sys.exit(1)
else:
    print('All cells in all notebooks passed AST syntax verification!')
