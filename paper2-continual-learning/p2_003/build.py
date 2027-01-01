"""New requests for P2-003 (.venv-bfcl) -> data/processed/p2_003/new/items_{public,hidden}.jsonl. Same generators and templates as P2-002, new values, fewer candidate lists."""
import os
import sys
from pathlib import Path

if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable, *sys.argv])
P2 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P2 / "p2_002"))
import build as B  # noqa: E402

DATA = P2.parent / "data/processed"
B.OUT, B.SEED, B.TAG, B.MANIFEST = DATA / "p2_003/new", 40001, "p2_003", "P2_003_items_manifest.json"
B.N_LISTS, B.PER_CORE, B.PER_EXP, B.PER_ORD, B.MIN_IN = 12, 8, 4, 6, 4
B.EARLIER = (DATA / "p2_002/items_public.jsonl",)
B.main()
