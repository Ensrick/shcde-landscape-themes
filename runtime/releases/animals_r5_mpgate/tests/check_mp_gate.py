"""FWP-U-36a source check: every simulation write in AnimalRuntime.cs sits behind the multiplayer gate.

    py -3 check_mp_gate.py <release src folder>      (default: ../src next to this file)

RED on animals_r5_se2144 (0.2.3.1): Tick writes the Hyena tables and per-unit HP/speed with no
multiplayer test, and Projectile overrides bear damage unconditionally. GREEN when:
  - Projectile returns on `!session.SinglePlayerConfirmed` before any other work;
  - Tick calls session.Scan(Networked(), ...) and returns unless BalanceAllowed, before the first
    per-unit Set* call;
  - the network predicate covers both a multiplayer game and a Steam lobby and treats an exception
    as networked;
  - Begin() (every map/save/editor load) calls session.WorldChanging;
  - no global Hyena table setter is called outside the HyenaTables adapter.
"""
import re
import sys
from pathlib import Path


def body(text, signature):
    start = text.find(signature)
    if start < 0:
        return None
    brace = text.find('{', start)
    depth = 0
    for i in range(brace, len(text)):
        depth += {'{': 1, '}': -1}.get(text[i], 0)
        if depth == 0:
            return text[brace + 1:i]
    return None


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / 'src'
    text = (src / 'AnimalRuntime.cs').read_text(encoding='utf-8')
    failures = []

    projectile = body(text, 'void Projectile(')
    if projectile is None:
        failures.append('Projectile handler not found')
    else:
        first = projectile.strip().splitlines()[0] if projectile.strip() else ''
        lines = [l.strip() for l in projectile.strip().splitlines() if l.strip() and not l.strip().startswith('//')]
        if not lines or lines[0] != 'if (!session.SinglePlayerConfirmed) return;':
            failures.append('Projectile does not return on !session.SinglePlayerConfirmed first (first statement: %r)' % (lines[0] if lines else first))

    tick = body(text, 'internal unsafe void Tick()')
    if tick is None:
        failures.append('Tick not found')
    else:
        scan = tick.find('session.Scan(Networked()')
        allowed = tick.find('if (!gateResult.BalanceAllowed) return;')
        first_set = min([m.start() for m in re.finditer(r'\bapi\.Set\w+\(', tick)] or [len(tick)])
        if scan < 0:
            failures.append('Tick does not call session.Scan(Networked(), ...)')
        if allowed < 0 or allowed < scan:
            failures.append('Tick does not return unless BalanceAllowed after the scan')
        if scan >= 0 and allowed >= 0 and first_set < allowed:
            failures.append('Tick has a per-unit Set* call before the gate')
        if re.search(r'SetDefaultHealth|SetMeleeDamageFromTo', tick):
            failures.append('Tick writes a global Hyena table directly')

    networked = body(text, 'private bool Networked()')
    if networked is None or 'IsMultiplayerGame()' not in networked or 'IsLobbyEnvironment()' not in networked \
            or 'return true;' not in networked:
        failures.append('Networked() must test IsMultiplayerGame and IsLobbyEnvironment and fail closed')

    begin = body(text, 'private void Begin()')
    if begin is None or 'session.WorldChanging(tables)' not in begin:
        failures.append('Begin() does not restore owned tables through session.WorldChanging')

    adapter = body(text, 'class HyenaTables')
    outside = text.replace(adapter, '') if adapter else text
    for name in ('SetDefaultHealth', 'SetMeleeDamageFromTo'):
        if re.search(r'Instance\.' + name + r'\(|api\.' + name + r'\(', outside):
            failures.append(name + ' is called outside the HyenaTables adapter')

    for f in failures:
        print('FAIL ' + f)
    print(('PASS' if not failures else 'FAIL') + ' FWP-U-36a source gate: ' + str(src))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
