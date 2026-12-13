#!/usr/bin/env python3
"""Small stdlib-only repository safety and syntax linter."""
import json, re, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
errors=[]
def fail(msg): errors.append(msg)
for folder in (ROOT/'.claude/agents',ROOT/'.claude/commands'):
    front_required = {'name','description','tools'} if folder.name == 'agents' else {'description','argument-hint','allowed-tools'}
    for path in sorted(folder.glob('*.md')):
        text=path.read_text(encoding='utf-8')
        match=re.match(r'^---\n(.*?)\n---\n',text,re.S)
        if not match:
            fail(f'{path.relative_to(ROOT)}: missing/invalid frontmatter'); continue
        keys=set(re.findall(r'^([a-z][a-z-]*):',match.group(1),re.M))
        missing=front_required-keys
        if missing: fail(f'{path.relative_to(ROOT)}: missing frontmatter keys {sorted(missing)}')
settings=ROOT/'.claude/settings.json'
try: json.loads(settings.read_text(encoding='utf-8'))
except Exception as e: fail(f'.claude/settings.json invalid JSON: {e}')
for path in ROOT.rglob('*'):
    if not path.is_file() or '.git' in path.parts or path.suffix=='.db': continue
    try: text=path.read_text(encoding='utf-8')
    except (UnicodeDecodeError,OSError): continue
    if re.search(r'sk-[A-Za-z0-9_-]{12,}|(?i:api_key)\s*=\s*[^\s]+',text): fail(f'{path.relative_to(ROOT)}: possible secret pattern')
claude=(ROOT/'CLAUDE.md').read_text(encoding='utf-8')
if not claude.startswith("Only send emails or invites when the owner says to; never invent business details or contact anyone without the owner's instruction."):
    fail('CLAUDE.md first rule line missing or changed')
for path in (ROOT/'brand-brain').glob('*.md'):
    if path.name=='README.md': continue
    if 'Questions for the owner' not in path.read_text(encoding='utf-8'): fail(f'{path.relative_to(ROOT)} missing Questions for the owner')
for topic in ('tone','hooks','no-go','guide','promise','buyers','proof','numbers'):
    if not (ROOT/'.claude/commands'/f'{topic}.md').exists(): fail(f'missing brand command {topic}.md')
    if not (ROOT/'brand-brain'/f'{topic}.md').exists(): fail(f'missing brand file {topic}.md')
for path in (ROOT/'.claude/agents').glob('*.md'):
    text=path.read_text(encoding='utf-8')
    match=re.search(r'^tools:\s*(.*)$',text,re.M)
    if not match: fail(f'{path.name}: missing tools list'); continue
    tools=[x.strip() for x in match.group(1).split(',')]
    if any('mcp__' in x.lower() for x in tools): fail(f'{path.name}: MCP tool prohibited')
    if any(x.lower() in ('webfetchwrite','websearchwrite','write-network','edit-network') for x in tools): fail(f'{path.name}: network write tool prohibited')
for path in list((ROOT/'data').glob('*.py'))+list((ROOT/'scripts').glob('*.py')):
    try: compile(path.read_text(encoding='utf-8'),str(path),'exec')
    except SyntaxError as e: fail(f'{path.relative_to(ROOT)} compile error: {e}')
if errors:
    print('\n'.join('FAIL: '+e for e in errors)); sys.exit(1)
print('lint OK')
