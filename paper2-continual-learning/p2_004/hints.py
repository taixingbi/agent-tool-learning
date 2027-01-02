"""Retry prompts of P2-004. Same wording as P2-003; only the arm names follow the P2-004 specification.

  R0 plain retry            R1 previous call and result         R2 R1 + the agent's own diagnosis       R3 R1 + names of suspected parameters
  R4 R3 + evidence          R5 R1 + general advice              R6 as R4 with the truly wrong parameters (oracle)      R7 the full right call (oracle control)
R3 and R4 read another model's own answer, for parameter NAMES only. R6 and R7 read the hidden reference and never enter the experience bank."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "p2_003"), str(HERE.parent / "p2_002")]
import evidence as V  # noqa: E402
import recover as C  # noqa: E402

P, A, S, R = C.P, C.A, C.S, C.R
OLD = {"R0": "R0", "R1": "R1", "R3": "R3", "R4": "R4", "R5": "R2", "R6": "R4o", "R7": "R5"}          # P2-004 name -> P2-003 name
ORACLE = ("R6", "R7")


def prompt(item, att, arm, other=None, ref=None, wrong=None, diag=None):
    """-> (messages, hint)."""
    if arm == "R2":
        return P.correction(item, att, diag), diag or ""
    if arm in ORACLE:
        return C.prompt(item, att, OLD[arm], None, ref, wrong)
    return C.prompt(item, att, OLD[arm], other)
