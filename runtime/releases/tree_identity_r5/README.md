# Tree identity correction 0.4.2

PROPOSED; replaces installed 0.4.1 only through committed-source installer.
L-18 stays open. Author reports ground works, new trees remain desert.

Native spawn returns an array slot; public SE lookup subtracts one. The new
read-only VegetationIdentity adapter validates layout/bounds/live identity and
reads the native slot directly through the SE span. Creation, deletion and
growth use the same contract. It does not modify native vegetation or art.

Working ground sources retained exactly (apart from release version).
Bounded tree event/record/resolve/assignment counters expose the next failing
stage; repetitive tree-refresh lines replaced with aggregate counters.

See docs/engineering/L18_TREE_041_FAILURE_REVIEW.md in repository root.
Install: tools/diagnostics/install_tree_repair_r5.py --game GAME --install.
It builds/tests committed inputs, preserves all art/data, backs up0.4.1 and
patches DLL/info only. No game launch or desktop input.
