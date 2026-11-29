"""Lance tous les tests/test_*.py et affiche « OK n/n » (sortie 0) ou nomme les tests en écart (sortie 1).
Un test réussit si son code de retour est 0, que sa sortie contient une ligne « OK » et aucun « ÉCART » :
plusieurs tests rendent 0 même en écart, le code de retour seul ne suffit donc pas.
Un nouveau fichier tests/test_*.py est pris en compte automatiquement."""
import glob, os, subprocess, sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
tests = sorted(glob.glob(os.path.join(ICI, "test_*.py")))
if not tests:
    print("ÉCART : aucun test trouvé dans tests/")
    sys.exit(1)

ko = []
for t in tests:
    nom = os.path.basename(t)
    p = subprocess.run([sys.executable, t], capture_output=True, text=True, cwd=RACINE)
    sortie = p.stdout + p.stderr
    lignes = [l.strip() for l in sortie.splitlines() if l.strip()]
    ok = p.returncode == 0 and "ÉCART" not in sortie and any(l.startswith("OK") for l in lignes)
    print(f"{'OK   ' if ok else 'ÉCART'} {nom}" + ("" if ok else f" (code {p.returncode}) : {(lignes[-1] if lignes else 'aucune sortie')[:200]}"))
    if not ok:
        ko.append(nom)

if ko:
    print(f"ÉCART : {len(ko)}/{len(tests)} test(s) en échec : {', '.join(ko)}")
    sys.exit(1)
print(f"OK {len(tests)}/{len(tests)}")
