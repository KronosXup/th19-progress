"""Memory-only namespace boundary, standard library only."""

import contextlib
import fcntl
import hashlib
import os
import subprocess
from pathlib import Path


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stamp(files):
    return sha("".join(sha(files[k]) + "  " + k + "\n" for k in sorted(files)).encode())


def seal(data):
    fd = os.memfd_create("audit", os.MFD_CLOEXEC | os.MFD_ALLOW_SEALING)
    try:
        check(os.write(fd, data) == len(data), "short sealed write")
        os.lseek(fd, 0, os.SEEK_SET)
        flags = fcntl.F_SEAL_SEAL | fcntl.F_SEAL_WRITE | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_GROW
        fcntl.fcntl(fd, fcntl.F_ADD_SEALS, flags)
        check(fcntl.fcntl(fd, fcntl.F_GET_SEALS) & flags == flags, "memory seal not applied")
        return fd
    except BaseException:
        os.close(fd)
        raise


def isolated(files, argv, *, nested=False, timeout=200, expect=0):
    command = [
        "/usr/bin/bwrap",
        "--die-with-parent",
        "--new-session",
        "--unshare-all",
        "--unshare-user",
        "--cap-drop",
        "ALL",
        "--clearenv",
        "--setenv",
        "PATH",
        "/usr/bin:/bin",
        "--setenv",
        "HOME",
        "/tmp",
        "--setenv",
        "LANG",
        "C.UTF-8",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib",
        "/lib64",
        "--symlink",
        "usr/bin",
        "/bin",
        "--dir",
        "/etc",
        "--ro-bind",
        "/etc/ld.so.cache",
        "/etc/ld.so.cache",
        "--ro-bind",
        "/etc/fonts",
        "/etc/fonts",
        "--dev",
        "/dev",
        "--proc",
        "/proc",
        "--tmpfs",
        "/tmp",
        "--chdir",
        "/tmp",
    ]
    if not nested:
        command += ["--disable-userns", "--assert-userns-disabled"]
    with contextlib.ExitStack() as cleanup:
        fds = []
        for k, b in sorted(files.items()):
            check(k.startswith("/") and ".." not in Path(k).parts and str(Path(k)) == k, "bad virtual path")
            fd = seal(b)
            cleanup.callback(os.close, fd)
            fds.append(fd)
            command += ["--perms", "0444", "--ro-bind-data", str(fd), k]
        command += ["--remount-ro", "/", "--", *argv]
        run = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={"PATH": "/usr/bin:/bin"},
            timeout=timeout,
            pass_fds=fds,
        )
        if run.returncode != expect:
            raise RuntimeError(
                f"isolated process {run.returncode}: " + run.stderr.decode(errors="replace")[-1800:]
            )
        return run.stdout
