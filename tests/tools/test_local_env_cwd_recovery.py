"""Tests for LocalEnvironment recovery when ``self.cwd`` is deleted.

When a tool call inside the persistent terminal session ``rm -rf``'s its own
working directory, the next ``subprocess.Popen(..., cwd=self.cwd)`` would
otherwise raise ``FileNotFoundError`` before bash starts, wedging every
subsequent terminal/file-tool call until the gateway restarts.

Regression coverage for https://github.com/NousResearch/hermes-agent/issues/17558.
"""

import os
import shutil
import tempfile
import threading
from unittest.mock import MagicMock, patch

from tools.environments.local import (
    LocalEnvironment,
    _msys_to_windows_path,
    _resolve_safe_cwd,
)


class TestResolveSafeCwd:
    """Pure-function unit tests for the recovery helper."""

    def test_returns_cwd_when_directory_exists(self, tmp_path):
        path = str(tmp_path)
        assert _resolve_safe_cwd(path) == path

    def test_walks_up_to_first_existing_ancestor(self, tmp_path):
        nested = tmp_path / "child" / "grandchild"
        nested.mkdir(parents=True)
        deleted = str(nested)
        shutil.rmtree(tmp_path / "child")

        # The deepest existing ancestor on the path is tmp_path itself.
        assert _resolve_safe_cwd(deleted) == str(tmp_path)

    def test_falls_back_when_path_is_empty(self):
        assert _resolve_safe_cwd("") == tempfile.gettempdir()

    def test_returns_tempdir_when_nothing_on_path_exists(self, monkeypatch):
        monkeypatch.setattr(os.path, "isdir", lambda p: False)
        assert _resolve_safe_cwd("/no/such/dir") == tempfile.gettempdir()

    def test_returns_root_when_only_root_exists(self, monkeypatch):
        """If every ancestor except the filesystem root is gone, the root
        itself is still a valid recovery target — don't skip it just because
        ``os.path.dirname('/') == '/'`` is the loop's exit condition."""
        sep = os.path.sep
        monkeypatch.setattr(os.path, "isdir", lambda p: p == sep)
        assert _resolve_safe_cwd("/no/such/deep/dir") == sep


def _fake_interrupt():
    return threading.Event()


def _make_fake_popen(captured: dict, fds: list):
    """Build a fake ``Popen`` whose ``stdout`` exposes a real OS file
    descriptor so ``BaseEnvironment._wait_for_process`` can call
    ``select.select([fd], ...)`` and ``os.read(fd, ...)`` against it without
    tripping ``TypeError: fileno() returned a non-integer`` from a MagicMock
    ``fileno()`` (or worse, accidentally reading from the test runner's own
    stdout).

    The pipe's write end is closed immediately so the drain loop sees EOF on
    the first iteration.  Every fd handed out is appended to ``fds`` so the
    caller can clean up after the test.
    """
    def fake_popen(cmd, **kwargs):
        captured["cwd"] = kwargs.get("cwd")
        captured["env"] = kwargs.get("env", {})
        read_fd, write_fd = os.pipe()
        os.close(write_fd)
        stdout = os.fdopen(read_fd, "rb", buffering=0)
        fds.append(stdout)
        proc = MagicMock()
        proc.poll.return_value = 0
        proc.returncode = 0
        proc.stdout = stdout
        proc.stdin = MagicMock()
        return proc
    return fake_popen


def _close_fds(fds):
    for f in fds:
        try:
            f.close()
        except Exception:
            pass


class TestRunBashCwdRecovery:
    """End-to-end recovery: deleted ``self.cwd`` must not crash Popen."""

    def test_recovers_when_cwd_deleted_after_init(self, tmp_path, caplog):
        """Reproduces the wedge from #17558: cwd was valid when the
        snapshot was taken, but a subsequent command deleted it before the
        next ``Popen``."""
        wedged = tmp_path / "wedge-repro"
        wedged.mkdir()

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=str(wedged), timeout=10)

        # The previous tool call deleted the working directory.
        shutil.rmtree(wedged)
        assert env.cwd == str(wedged) and not os.path.isdir(env.cwd)

        captured = {}
        fds: list = []
        try:
            with patch("tools.environments.local._find_bash", return_value="/bin/bash"), \
                 patch("subprocess.Popen", side_effect=_make_fake_popen(captured, fds)), \
                 patch("tools.terminal_tool._interrupt_event", _fake_interrupt()), \
                 caplog.at_level("WARNING", logger="tools.environments.local"):
                env.execute("echo hello")
        finally:
            _close_fds(fds)

        # Popen must have been handed a real, existing directory.
        assert captured["cwd"] == str(tmp_path)
        assert os.path.isdir(captured["cwd"])

        # ``self.cwd`` is updated so the next call doesn't re-warn.
        assert env.cwd == str(tmp_path)

        # The warning surfaces the wedge so it isn't silently masked.
        assert any("missing on disk" in rec.message for rec in caplog.records)

    def test_no_warning_when_cwd_still_exists(self, tmp_path, caplog):
        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=str(tmp_path), timeout=10)

        captured = {}
        fds: list = []
        try:
            with patch("tools.environments.local._find_bash", return_value="/bin/bash"), \
                 patch("subprocess.Popen", side_effect=_make_fake_popen(captured, fds)), \
                 patch("tools.terminal_tool._interrupt_event", _fake_interrupt()), \
                 caplog.at_level("WARNING", logger="tools.environments.local"):
                env.execute("echo hello")
        finally:
            _close_fds(fds)

        assert captured["cwd"] == str(tmp_path)
        assert env.cwd == str(tmp_path)
        assert not any("missing on disk" in rec.message for rec in caplog.records)


class TestUpdateCwdRejectsMissingPaths:
    """``_update_cwd`` must not propagate a deleted path back into ``self.cwd``."""

    def test_skips_assignment_when_marker_path_missing(self, tmp_path):
        original = tmp_path / "starting"
        original.mkdir()

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=str(original), timeout=10)

        # Simulate the stale-marker case: the prior command's ``pwd -P`` left
        # a path in the cwd file, but that path has since been deleted.
        deleted = tmp_path / "wedge-repro"
        with open(env._cwd_file, "w") as f:
            f.write(str(deleted))

        env._update_cwd({"output": "", "returncode": 0})

        assert env.cwd == str(original)

    def test_accepts_assignment_when_marker_path_exists(self, tmp_path):
        original = tmp_path / "starting"
        original.mkdir()
        new_dir = tmp_path / "next"
        new_dir.mkdir()

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=str(original), timeout=10)

        with open(env._cwd_file, "w") as f:
            f.write(str(new_dir))

        env._update_cwd({"output": "", "returncode": 0})

        assert env.cwd == str(new_dir)

    def test_accepts_msys_form_marker_path_on_windows(
        self, tmp_path, monkeypatch
    ):
        """Reproduces the second half of #23846: ``pwd -P`` on Git Bash
        writes an MSYS-form path (``/c/Users/...``) to the cwd marker file.
        Without normalization in :meth:`_update_cwd`, ``os.path.isdir``
        rejects the MSYS form and the cwd silently stays at the previous
        value — so every ``cd`` inside a Git Bash session is lost.
        """
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)

        original = tmp_path / "starting"
        original.mkdir()

        msys_marker = "/c/Users/user/repo"
        native_equivalent = "C:\\Users\\user\\repo"

        monkeypatch.setattr(
            os.path, "isdir", lambda p: p == native_equivalent
        )

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=str(original), timeout=10)

        with open(env._cwd_file, "w") as f:
            f.write(msys_marker)

        env._update_cwd({"output": "", "returncode": 0})

        # cwd is updated AND stored in native form so the next Popen
        # invocation does not need to re-normalize.
        assert env.cwd == native_equivalent, (
            f"Expected ``cd`` in bash to be tracked as {native_equivalent!r}; "
            f"got {env.cwd!r} (#23846)"
        )


# ---------------------------------------------------------------------------
# MSYS / Git Bash cwd handling (#23846)
# ---------------------------------------------------------------------------


class TestMsysToWindowsPath:
    """Unit tests for the MSYS2 / Git Bash path normalizer.

    All tests force ``_IS_WINDOWS=True`` so they run on every CI host.  A
    final section verifies the platform short-circuit (no-op off Windows).
    """

    def test_converts_lowercase_drive(self, monkeypatch):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert _msys_to_windows_path("/c/Users/user") == "C:\\Users\\user"

    def test_converts_uppercase_drive(self, monkeypatch):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert _msys_to_windows_path("/D/Projects/hermes") == "D:\\Projects\\hermes"

    def test_converts_drive_root(self, monkeypatch):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert _msys_to_windows_path("/c/") == "C:\\"

    def test_converts_nested_path_with_spaces(self, monkeypatch):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert (
            _msys_to_windows_path("/c/Users/My Name/repo")
            == "C:\\Users\\My Name\\repo"
        )

    def test_already_native_windows_path_unchanged(self, monkeypatch):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert (
            _msys_to_windows_path("C:\\Users\\user") == "C:\\Users\\user"
        )

    def test_posix_path_without_drive_prefix_unchanged(self, monkeypatch):
        """``/etc/foo`` and ``/usr/bin`` are NOT drive-letter MSYS paths."""
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert _msys_to_windows_path("/etc/foo") == "/etc/foo"
        assert _msys_to_windows_path("/usr/bin/python") == "/usr/bin/python"

    def test_multi_letter_pseudo_drive_unchanged(self, monkeypatch):
        """``/abc/...`` is not a Windows drive — must NOT be rewritten."""
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert _msys_to_windows_path("/abc/d/file") == "/abc/d/file"

    def test_empty_string_unchanged(self, monkeypatch):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        assert _msys_to_windows_path("") == ""

    def test_non_windows_host_is_noop(self, monkeypatch):
        """On Linux/macOS, ``/c/...`` is a legitimate POSIX path — preserve it."""
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", False)
        assert _msys_to_windows_path("/c/Users/user") == "/c/Users/user"
        assert _msys_to_windows_path("/d/anything") == "/d/anything"


class TestResolveSafeCwdMsys:
    """``_resolve_safe_cwd`` must normalize MSYS paths before the isdir check."""

    def test_msys_path_returned_in_native_form_when_target_exists(
        self, tmp_path, monkeypatch
    ):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)
        # `tmp_path` already exists on disk; pretend it's been handed to us
        # in MSYS form by constructing the equivalent `/c/...` representation
        # via the same conversion rules the helper inverts.
        native = str(tmp_path)
        # Re-build an MSYS prefix that maps back to ``native`` so we can be
        # sure ``isdir`` succeeds after normalization.  Skip the test on hosts
        # where the temp dir doesn't have a recognisable drive prefix (POSIX
        # CI runners shouldn't produce one anyway under monkeypatch).
        if len(native) < 2 or native[1] != ":":
            # Synthesise a fake MSYS path to a known-existing dir.  Patch
            # ``os.path.isdir`` to recognise the converted form.
            msys_in = "/x/this/should/not/match/any/real/dir"
            calls = {}

            def _fake_isdir(p):
                calls["last"] = p
                return p == "X:\\this\\should\\not\\match\\any\\real\\dir"

            monkeypatch.setattr(os.path, "isdir", _fake_isdir)
            result = _resolve_safe_cwd(msys_in)
            assert result == "X:\\this\\should\\not\\match\\any\\real\\dir", (
                "Expected the helper to normalize MSYS form before isdir; "
                f"isdir was last asked about {calls.get('last')!r}"
            )
            return

        drive_letter = native[0]
        rest = native[2:].replace("\\", "/")
        msys_in = f"/{drive_letter.lower()}{rest}"

        result = _resolve_safe_cwd(msys_in)
        # Native form, isdir succeeded — no fallback to temp dir.
        assert result == native.replace("/", "\\") or result == native, (
            f"Expected {native!r} or its backslash form, got {result!r}"
        )

    def test_msys_path_not_returned_on_non_windows(self, tmp_path, monkeypatch):
        """Sanity: on Linux/macOS, ``/c/foo`` either matches a real path or
        falls back to an existing ancestor — but the input is never rewritten
        to ``C:\\foo``."""
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", False)
        result = _resolve_safe_cwd("/c/no/such/dir/exists")
        assert "\\" not in result
        assert not result.startswith("C:")

    def test_msys_path_with_missing_target_walks_up_in_native_form(
        self, monkeypatch
    ):
        """When the converted Windows path is itself missing, the parent walk
        proceeds in *native* form — ``os.path.isdir`` is never called with an
        MSYS form.

        We deliberately do NOT assert the eventual return value here; the
        loop body uses ``os.path.dirname`` whose split semantics differ
        between POSIX and Windows runners, and the bug under test is about
        what's *checked*, not what's returned.  ``TestResolveSafeCwd`` already
        pins the walk-up + tempdir-fallback contract.
        """
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)

        visited: list[str] = []

        def _fake_isdir(p):
            visited.append(p)
            return False  # nothing exists — exercise the full walk-up path

        monkeypatch.setattr(os.path, "isdir", _fake_isdir)
        _resolve_safe_cwd("/c/Users/user")

        # Critically, ``os.path.isdir`` is NEVER called with an MSYS form —
        # all checks are against the native conversion produced by
        # ``_msys_to_windows_path``.  This is the invariant that fixes
        # #23846: every membership check on the way up the tree uses the
        # native representation, so a path that exists in reality cannot
        # silently miss because of slash direction.
        assert visited, "_resolve_safe_cwd never called isdir at all"
        assert all("/c/" not in p for p in visited), (
            f"isdir was called with MSYS paths: {visited!r}"
        )


class TestRunBashMsysCwdNoSpurriousWarning:
    """End-to-end: an MSYS-form cwd that resolves to an existing native
    directory must not emit the "missing on disk" WARNING and must hand
    Popen the native form (#23846)."""

    def test_no_warning_and_native_cwd_for_msys_input(
        self, tmp_path, caplog, monkeypatch
    ):
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)

        # Pretend the user's session is hosted in `tmp_path`, but the
        # environment exposes it as an MSYS-form path.  We arrange for
        # ``os.path.isdir`` to return True only for the native form so the
        # test catches both the "normalize first" requirement and the
        # "warning is suppressed when paths are equal modulo formatting"
        # requirement.
        native = str(tmp_path)
        # Build a synthetic MSYS representation regardless of what platform
        # the test actually runs on.
        msys_in = "/h/test/cwd"
        native_equivalent = "H:\\test\\cwd"

        def _fake_isdir(p):
            return p == native_equivalent or p == native

        monkeypatch.setattr(os.path, "isdir", _fake_isdir)

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=msys_in, timeout=10)

        captured = {}
        fds: list = []
        try:
            with patch("tools.environments.local._find_bash", return_value="/bin/bash"), \
                 patch("subprocess.Popen", side_effect=_make_fake_popen(captured, fds)), \
                 patch("tools.terminal_tool._interrupt_event", _fake_interrupt()), \
                 caplog.at_level("WARNING", logger="tools.environments.local"):
                env.execute("echo hello")
        finally:
            _close_fds(fds)

        # 1. Popen got the native form — not the MSYS slashes.
        assert captured["cwd"] == native_equivalent, (
            f"Popen was handed {captured['cwd']!r}; expected the native "
            f"Windows form {native_equivalent!r}"
        )
        # 2. ``self.cwd`` is also normalized so the next call doesn't re-check.
        assert env.cwd == native_equivalent
        # 3. The bug repro: no "missing on disk" WARNING.
        spurious = [r for r in caplog.records if "missing on disk" in r.message]
        assert spurious == [], (
            f"Expected zero 'missing on disk' WARNINGs for a valid MSYS cwd; "
            f"got {len(spurious)} (#23846): "
            f"{[r.message for r in spurious]}"
        )

    def test_repeated_msys_calls_dont_spam_warning(
        self, tmp_path, caplog, monkeypatch
    ):
        """Simulates 10 terminal calls in one session — the original reproducer.
        Without the fix this would log 10 WARNINGs (one per call)."""
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)

        msys_in = "/c/Users/user"
        native_equivalent = "C:\\Users\\user"

        monkeypatch.setattr(os.path, "isdir", lambda p: p == native_equivalent)

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd=msys_in, timeout=10)

        with patch("tools.environments.local._find_bash", return_value="/bin/bash"), \
             patch("tools.terminal_tool._interrupt_event", _fake_interrupt()), \
             caplog.at_level("WARNING", logger="tools.environments.local"):
            for i in range(10):
                captured: dict = {}
                fds: list = []
                try:
                    with patch(
                        "subprocess.Popen",
                        side_effect=_make_fake_popen(captured, fds),
                    ):
                        env.execute(f"echo iteration {i}")
                finally:
                    _close_fds(fds)
                assert captured["cwd"] == native_equivalent

        spurious = [r for r in caplog.records if "missing on disk" in r.message]
        assert spurious == [], (
            f"Expected zero 'missing on disk' WARNINGs across 10 terminal "
            f"calls; got {len(spurious)} (#23846)"
        )

    def test_warning_still_fires_when_msys_path_is_actually_gone(
        self, caplog, monkeypatch
    ):
        """The fix must NOT silence the legitimate #17558 recovery warning —
        if the cwd is genuinely missing (after MSYS normalization), the
        operator still wants to know."""
        monkeypatch.setattr("tools.environments.local._IS_WINDOWS", True)

        # Native form does not exist; only the temp dir does.
        monkeypatch.setattr(
            os.path, "isdir", lambda p: p == tempfile.gettempdir()
        )

        with patch.object(LocalEnvironment, "init_session", autospec=True, return_value=None):
            env = LocalEnvironment(cwd="/c/no/such/dir", timeout=10)

        captured: dict = {}
        fds: list = []
        try:
            with patch("tools.environments.local._find_bash", return_value="/bin/bash"), \
                 patch("subprocess.Popen", side_effect=_make_fake_popen(captured, fds)), \
                 patch("tools.terminal_tool._interrupt_event", _fake_interrupt()), \
                 caplog.at_level("WARNING", logger="tools.environments.local"):
                env.execute("echo hello")
        finally:
            _close_fds(fds)

        warns = [r for r in caplog.records if "missing on disk" in r.message]
        assert len(warns) == 1, (
            "The legitimate cwd-was-deleted warning must still surface; "
            f"got {len(warns)} WARNINGs"
        )
        # The warning text reports the normalized form, not the MSYS input —
        # operators copy/paste this into bug reports and want a path their
        # shell can navigate to.  ``%r`` escapes backslashes (``C:\\no\\…``)
        # so check the unambiguous parts of the literal rendering instead of
        # the raw string.
        rendered = warns[0].getMessage()
        assert "C:" in rendered, (
            f"Warning should reference the native drive letter; got {rendered!r}"
        )
        assert "/c/no" not in rendered, (
            f"Warning still contains the MSYS form; got {rendered!r}"
        )
