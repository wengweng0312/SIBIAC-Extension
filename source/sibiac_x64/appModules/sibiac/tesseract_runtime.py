# Modified by Wengweng Chen, 2026-12-30.
"""Isolated command-line OCR runtime; never load OCR DLLs into NVDA."""
import os
import shutil
import subprocess

OCR_TIMEOUT = 30


def runtime_candidates():
    addon = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    bundled = os.path.join(addon, "tesseract5", "tesseract.exe")
    paths = [bundled]
    for key, default in (("ProgramFiles", r"C:\Program Files"),
                         ("ProgramFiles(x86)", r"C:\Program Files (x86)")):
        paths.append(os.path.join(os.environ.get(key, default), "Tesseract-OCR", "tesseract.exe"))
    paths.append(shutil.which("tesseract"))
    seen = set()
    for path in paths:
        if not path:
            continue
        path = os.path.abspath(path)
        norm = os.path.normcase(path)
        if norm in seen:
            continue
        seen.add(norm)
        if os.path.isfile(path):
            yield path, norm == os.path.normcase(bundled)


def run_tsv(image_path, timeout=None, psm=11, cancel_check=None, config=None):
    """Return UTF-8 TSV and diagnostics; a valid empty TSV is successful OCR."""
    attempts = []
    for exe, bundled in runtime_candidates():
        attempt = {"executable": exe, "bundled": bundled}
        attempts.append(attempt)
        cmd = [exe, os.path.abspath(image_path), "stdout"]
        data_dir = os.path.join(os.path.dirname(exe), "tessdata")
        if bundled and not os.path.isfile(os.path.join(data_dir, "eng.traineddata")):
            attempt["error"] = "Bundled English model is missing"
            continue
        if os.path.isfile(os.path.join(data_dir, "eng.traineddata")):
            cmd += ["--tessdata-dir", data_dir]
        cmd += ["-l", "eng", "--psm", str(psm), "-c", "tessedit_create_tsv=1"]
        for key, value in (config or {}).items():
            cmd += ["-c", "%s=%s" % (key, value)]
        env = os.environ.copy()
        if bundled:
            env.pop("TESSDATA_PREFIX", None)
        kwargs = {"stdout": subprocess.PIPE, "stderr": subprocess.PIPE,
                  "cwd": os.path.dirname(exe), "env": env}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            proc = subprocess.Popen(cmd, **kwargs)
            limit = OCR_TIMEOUT if timeout is None else timeout
            started = __import__("time").monotonic()
            while True:
                if cancel_check and cancel_check():
                    proc.kill();proc.communicate()
                    return "", {"backend":"tesseract-tsv","status":"cancelled","attempts":attempts}
                remaining = limit - (__import__("time").monotonic()-started)
                if remaining <= 0:
                    proc.kill();stdout,stderr=proc.communicate()
                    attempt["error"] = "OCR timed out after %s seconds" % limit
                    attempt["returncode"] = proc.returncode
                    break
                try:
                    stdout, stderr = proc.communicate(timeout=min(.15,remaining))
                    break
                except subprocess.TimeoutExpired:
                    continue
            if proc.returncode:
                attempt["error"] = stderr.decode("utf-8", "replace")[-1000:]
                attempt["returncode"] = proc.returncode
                continue
            text = stdout.decode("utf-8", "replace")
            if not text.startswith("level\tpage_num\t"):
                attempt["error"] = "OCR returned no valid TSV header"
                continue
            return text, {"backend": "tesseract-tsv", "executable": exe,
                          "bundled": bundled, "status": "ok", "attempts": attempts}
        except OSError as exc:
            attempt["error"] = str(exc)
    return "", {"backend": "tesseract-tsv", "status": "failed",
                "error": "No usable Tesseract TSV runtime", "attempts": attempts}
