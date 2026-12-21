import os
from pathlib import Path

assert os.getuid() != 0
assert not Path("/var/run/docker.sock").exists()
status = Path("/proc/self/status").read_text()
assert "CapEff:\t0000000000000000" in status and "NoNewPrivs:\t1" in status
for folder in ("/", "/project", "/project/app", "/project/shop", "/etc"):
    try:
        Path(folder, "probe").touch(exist_ok=False)
    except PermissionError:
        continue
    except OSError as exc:
        assert exc.errno == 30
    else:
        raise AssertionError(folder)
for folder in ("data", "artifacts", "/tmp"):
    probe = Path(folder, "probe")
    probe.touch(exist_ok=False)
    probe.unlink()
print("UID", os.getuid(), "нет прав и сокета Docker, запись в код и /etc запрещена, данные, логи и /tmp доступны")
