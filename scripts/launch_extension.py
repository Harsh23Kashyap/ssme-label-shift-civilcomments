"""Run the sealed extension once inside a gzip receipt. Usage: python launch_extension.py <python executable>."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(PKG, "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

receipt = os.path.join(PKG, "results", "extension", "receipt.json.gz")
r = integrity.run_with_receipt([sys.argv[1], os.path.join(PKG, "scripts", "run_extension.py")], receipt,
                               cwd=PKG, timeout=7200, inputs=[os.path.join(PKG, "PROTOCOL.md")])
sys.exit(r["returncode"] or 0)
