"""Rail 3,3 V aux pires cas prevus : batterie a 3,4 V, résistance équivalente de l’AP2112K. Echoue sous 3,0 V."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile

source = Path(__file__).with_name("ldo_transient.cir").read_text()
# Courant total en mA, dont 15 mA de CPU dans le modèle.
# 75 : radio a 9 dBm (firmware) ; 156 : 20 dBm, maximum du module.
# Dernier cas de sensibilité, hors profil nominal : les deux radios se chevauchent.
cases = [(3.6, 123, 0.417, False), (3.4, 75, 0.667, False),
         (3.4, 156, 0.667, False), (3.4, 156, 0.667, True)]
bad = False
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "case.cir"
    for voltage, current, resistance, overlap in cases:
        model = source
        edits = [
            (".param vbat=3.6", f".param vbat={voltage}"),
            ("pulse(0 108m", f"pulse(0 {current - 15}m"),
            ("/0.417)", f"/{resistance})"),
            ("v(in)=3.6 v(b)=3.6", f"v(in)={voltage} v(b)={voltage}"),
        ]
        if overlap:
            edits.extend([
                ("Rb b in 0.25", "Rb b in 0.50"),
                ("5m 5u 5u 4m", "11m 5u 5u 8m"),
                ("from=5m to=9m", "from=11m to=18.9m"),
            ])
        for old, new in edits:
            if model.count(old) != 1:
                raise ValueError(f"Modèle à actualiser pour {old}")
            model = model.replace(old, new)
        path.write_text(model.replace(".endc", "quit\n.endc"))
        result = subprocess.run(["ngspice", "-b", str(path)], text=True,
                                capture_output=True, check=True)
        for name, threshold in [('vmin_tx', 3.0), ('vmin_rf', 3.0), ('vrf', 2.9)]:
            match = re.search(rf"^{name}\s*=\s*([0-9.eE+-]+)", result.stdout, re.M)
            if not match:
                raise RuntimeError(result.stdout + result.stderr)
            value = float(match[1])
            print(f"simultané={overlap}, {voltage} V, {current} mA, {resistance} ohm -> {name} {value:.3f} V")
            bad |= value <= threshold
sys.exit(bad)
