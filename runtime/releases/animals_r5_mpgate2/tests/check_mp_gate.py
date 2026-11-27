"""FWP-U-36a source check: every simulation write in AnimalRuntime.cs sits behind the multiplayer gate,
and (0.2.3.3) a lobby object counts as networked only while no match runs.

    py -3 check_mp_gate.py <release src folder>      (default: ../src next to this file)

RED on animals_r5_se2144 (0.2.3.1): Tick writes the Hyena tables and per-unit HP/speed with no
multiplayer test, and Projectile overrides bear damage unconditionally.
RED on animals_r5_mpgate (0.2.3.2): Networked() returns IsMultiplayerGame() || IsLobbyEnvironment(),
so the native single-player skirmish lobby (Platform_Multiplayer.activeLobby) switches balance off.
GREEN when:
  - Projectile returns on `!session.SinglePlayerConfirmed` before any other work;
  - Tick calls session.Scan(ReadNetwork(), ...) and returns unless BalanceAllowed, before the first
    per-unit Set* call;
  - ReadNetwork reads IsMultiplayerGame, Director.SimRunning and IsLobbyEnvironment into an
    AnimalNetworkReading and marks an exception Unreadable;
  - the gate counts a lobby only when no match runs (LobbyCounts uses !reading.MatchRunning), treats
    Unreadable as networked, latches a real multiplayer match and clears the latch at a world change;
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
    gate_path = src / 'AnimalSessionGate.cs'
    gate = gate_path.read_text(encoding='utf-8') if gate_path.is_file() else ''
    failures = []

    projectile = body(text, 'void Projectile(')
    if projectile is None:
        failures.append('Projectile handler not found')
    else:
        lines = [l.strip() for l in projectile.strip().splitlines() if l.strip() and not l.strip().startswith('//')]
        if not lines or lines[0] != 'if (!session.SinglePlayerConfirmed) return;':
            failures.append('Projectile does not return on !session.SinglePlayerConfirmed first (first statement: %r)' % (lines[0] if lines else ''))

    tick = body(text, 'internal unsafe void Tick()')
    if tick is None:
        failures.append('Tick not found')
    else:
        scan = tick.find('session.Scan(ReadNetwork()')
        allowed = tick.find('if (!gateResult.BalanceAllowed) return;')
        first_set = min([m.start() for m in re.finditer(r'\bapi\.Set\w+\(', tick)] or [len(tick)])
        if scan < 0:
            failures.append('Tick does not call session.Scan(ReadNetwork(), ...)')
        if allowed < 0 or allowed < scan:
            failures.append('Tick does not return unless BalanceAllowed after the scan')
        if scan >= 0 and allowed >= 0 and first_set < allowed:
            failures.append('Tick has a per-unit Set* call before the gate')
        if re.search(r'SetDefaultHealth|SetMeleeDamageFromTo', tick):
            failures.append('Tick writes a global Hyena table directly')

    legacy = body(text, 'private bool Networked()')
    if legacy is not None and re.search(r'IsMultiplayerGame\(\)\s*\|\|\s*GameNetworkAPI\.IsLobbyEnvironment\(\)', legacy):
        failures.append('Networked() counts any lobby as multiplayer (0.2.3.2 skirmish regression)')
    reader = body(text, 'private AnimalNetworkReading ReadNetwork()')
    if reader is None:
        failures.append('ReadNetwork() not found')
    else:
        for needle, why in (('reading.MultiplayerGame = GameNetworkAPI.IsMultiplayerGame()', 'multiplayer game flag'),
                            ('director.SimRunning', 'Director.SimRunning (match running)'),
                            ('reading.LobbyPresent = GameNetworkAPI.IsLobbyEnvironment()', 'lobby flag'),
                            ('reading.Unreadable = true', 'exception marks the reading unreadable')):
            if needle not in reader:
                failures.append('ReadNetwork() misses ' + why)

    counts = re.search(r'static bool LobbyCounts\(AnimalNetworkReading reading\)\s*=>\s*([^;]+);', gate)
    if not counts or 'reading.LobbyPresent' not in counts.group(1) or '!reading.MatchRunning' not in counts.group(1):
        failures.append('Gate LobbyCounts must be LobbyPresent && !MatchRunning')
    scan_body = body(gate, 'internal AnimalGateResult Scan(AnimalNetworkReading reading')
    if scan_body is None:
        failures.append('Gate Scan(AnimalNetworkReading, ...) not found')
    else:
        if not re.search(r'bool networked = reading\.Unreadable \|\| multiplayerLatched \|\| result\.LobbyCounted;', scan_body):
            failures.append('Gate networked decision must be Unreadable || latched multiplayer || LobbyCounts')
        if 'if (reading.MultiplayerGame) multiplayerLatched = true;' not in scan_body:
            failures.append('Gate does not latch a real multiplayer match')
    world = body(gate, 'internal AnimalGateResult WorldChanging(')
    if world is None or 'multiplayerLatched = false;' not in world:
        failures.append('Gate WorldChanging does not clear the multiplayer latch')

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
    print(('PASS' if not failures else 'FAIL') + ' FWP-U-36a source gate (0.2.3.3 rule): ' + str(src))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
