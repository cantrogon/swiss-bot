import csv, os, tempfile
from contextlib import contextmanager

# ---- cross-platform file lock
if os.name == "nt":
    import msvcrt
    def _lock(f):   msvcrt.locking(f.fileno(), msvcrt.LK_LOCK, 1)
    def _unlock(f): msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
else:
    import fcntl
    def _lock(f):   fcntl.flock(f.fileno(), fcntl.LOCK_EX)
    def _unlock(f): fcntl.flock(f.fileno(), fcntl.LOCK_UN)

class _FileLock:
    def __init__(self, path): self.path = path
    def __enter__(self):
        self._f = open(self.path, "a+")
        _lock(self._f)
        return self
    def __exit__(self, *exc):
        try: _unlock(self._f)
        finally: self._f.close()

def _atomic_write(path, rows, header=None):
    dir_ = os.path.dirname(os.path.abspath(path)) or "."
    with tempfile.NamedTemporaryFile("w", newline="", delete=False, dir=dir_) as tmp:
        w = csv.writer(tmp)
        if header is not None:
            w.writerow(header)
        w.writerows(rows)
        tmp.flush(); os.fsync(tmp.fileno())
        tmp_path = tmp.name
    os.replace(tmp_path, path)  # atomic replace

@contextmanager
def csv_edit(path, has_header=False):
    """
    Transactional CSV editor.
    - Locks <path>.lock
    - Loads CSV (optionally with a header row)
    - Yields (rows, header) where rows is a list of lists you can mutate
    - On success: atomically writes back. On exception: no write.
    """
    lock_path = path + ".lock"
    with _FileLock(lock_path):
        with open(path, newline="") as f:
            r = csv.reader(f)
            header = next(r) if has_header else None
            rows = list(r) if has_header else [row for row in r]  # works both ways
        try:
            yield (rows, header)
        except Exception:
            # bubble up; nothing is written
            raise
        else:
            _atomic_write(path, rows, header if has_header else None)

@contextmanager
def csv_dict_edit(path):
    """
    Treats the first row as headers; yields (rows, fieldnames).
    On success, writes atomically; on exception, no write.
    """
    lock_path = path + ".lock"
    with _FileLock(lock_path):
        # Read
        with open(path, newline="") as f:
            dr = csv.DictReader(f)
            fieldnames = dr.fieldnames or []
            rows = [dict(row) for row in dr]

        tmp_path = None
        try:
            yield (rows, fieldnames)  # <- user mutates rows/fieldnames
        except Exception:
            raise
        else:
            # Write to a closed temp file, then atomic replace
            dir_ = os.path.dirname(os.path.abspath(path)) or "."
            tmp_fd, tmp_path = tempfile.mkstemp(dir=dir_, text=True)
            try:
                with os.fdopen(tmp_fd, "w", newline="") as tmp:
                    dw = csv.DictWriter(tmp, fieldnames=fieldnames)
                    dw.writeheader()
                    dw.writerows(rows)
                    tmp.flush()
                    os.fsync(tmp.fileno())
                os.replace(tmp_path, path)  # temp is CLOSED here
                tmp_path = None  # don't unlink below
            finally:
                if tmp_path and os.path.exists(tmp_path):
                    try:
                        os.unlink(tmp_path)
                    except OSError:
                        pass
