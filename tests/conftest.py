import os
import sys
import tempfile

# Aislar los datos de los tests ANTES de importar core.paths.
_tmp = tempfile.mkdtemp(prefix="pg-tests-")
os.environ["XDG_DATA_HOME"] = os.path.join(_tmp, "data")
os.environ["PRIVACY_GUARD_DB"] = os.path.join(_tmp, "test.db")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
