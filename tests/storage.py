"""File and recovery failures, with temporary documents and no PDF jobs or network."""
import errno, tempfile, unittest
from pathlib import Path
from unittest.mock import patch

from book import FILES, MAIN, ONE, TWO
from stage import Screen, program


class Storage(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        t = self.t = program(work.name)
        self.library = Path(work.name) / "library"
        for name, text in FILES.items():
            path = self.library / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.lake = self.library / "lake"
        self.one, self.main = self.lake / "one.tex", self.lake / "main.tex"
        self.ed = t.Editor(t.Config(), Screen())
        self.assertTrue(self.ed.open(str(self.one)))
        self.ed.builder.request = lambda root: None
        self.page = object.__new__(t.Page)  # exercise the browser actions without a server
        self.page.cfg, self.page.region, self.page.changed = self.ed.cfg, None, lambda: None

    def act(self, what, **fields):
        return self.page.act(self.ed, dict(do=what, **fields))

    def draft(self, path):
        ed = self.t.Editor(self.ed.cfg, Screen())
        self.assertTrue(ed.open(str(path)))
        ed.buf.set_text(path.read_text() + "Recovered text.\n")
        self.assertTrue(ed.safety(True))
        return Path(ed.copy_path(ed.buf))

    def test_write_failures_preserve_original(self):
        b, create = self.ed.buf, tempfile.NamedTemporaryFile
        self.one.chmod(0o640)
        b.set_text("New text.\n")
        for step in ("open", "write", "flush", "fsync", "replace"):
            error = OSError(errno.ENOSPC, "disk full")

            def failing_file(**kwargs):
                if step == "open":
                    raise error
                tmp = create(**kwargs)
                self.assertEqual(Path(tmp.name).parent, self.one.parent)
                tmp.write(b"partial")

                def fail(*args):
                    raise error
                setattr(tmp, step, fail)
                return tmp

            failure = (patch.object(self.t.os, step, side_effect=error) if step in ("fsync", "replace")
                       else patch.object(tempfile, "NamedTemporaryFile", failing_file))
            with self.subTest(step=step):
                with failure, self.assertRaises(OSError):
                    b.write()
                self.assertEqual(self.one.read_bytes(), ONE.encode())
                self.assertEqual(b.disk, ONE.encode())
                self.assertTrue(b.dirty)
                self.assertEqual(list(self.lake.glob(".texadillo-*")), [])
        b.write()
        self.assertEqual(self.one.read_bytes(), b.data())
        self.assertEqual(self.one.stat().st_mode & 0o777, 0o640)

    def test_retry_forced_and_timed_recovery(self):
        ed = self.ed
        p = Path(ed.copy_path(ed.buf))
        ed.buf.set_text("first draft")
        with patch.object(self.t.os, "replace", side_effect=OSError(errno.ENOSPC, "disk full")):
            self.assertFalse(ed.save())
            self.assertIn("NOT SAVED", ed.msg)
            self.assertIn("No safety copy", ed.msg)
            self.assertFalse(p.exists())
        self.assertTrue(ed.safety(True))
        self.assertTrue(p.read_bytes().endswith(b"\nfirst draft"))
        with patch.object(self.t.os, "fsync", side_effect=OSError(errno.ENOSPC, "disk full")):
            self.assertFalse(ed.save())
            self.assertIn("A safety copy is kept", ed.msg)
            ed.buf.set_text("next draft")
            self.assertFalse(ed.save())
            self.assertIn("older safety copy", ed.msg)
        self.assertTrue(p.read_bytes().endswith(b"\nfirst draft"))
        ed.saved_t = 0
        self.assertTrue(ed.safety())
        self.assertTrue(p.read_bytes().endswith(b"\nnext draft"))
        self.assertTrue(ed.save())
        self.assertFalse(p.exists())

    def test_save_and_store_recreate_or_report_failure(self):
        for action in ("save", "store"):
            self.one.unlink()
            self.assertIn("saving", self.act("follow")["note"])
            self.assertIsNone(self.act("store", git=True))
            self.assertFalse(self.one.exists())
            with patch.object(self.ed.buf, "write", side_effect=OSError(errno.EACCES, "no access")):
                error = self.act(action)
                self.assertIn("NOT SAVED", error)
                self.assertIn("A safety copy is kept", error)
            self.assertIsNone(self.act(action))
            self.assertEqual(self.one.read_bytes(), ONE.encode())

    def test_pending_main_draft_blocks_changes_before_files_move(self):
        p = self.draft(self.main)
        saved = p.read_bytes()
        two = str(self.lake / "two.tex")
        for action, args in [("rename", dict(path=two, name="second")), ("remove", dict(path=two)),
                             ("part", dict(title="After")), ("tikz", {})]:
            with self.subTest(action=action):
                self.assertIn("main.tex", self.act(action, **args))
                self.assertEqual(p.read_bytes(), saved)
                self.assertEqual(self.main.read_text(), MAIN)
                self.assertEqual(Path(two).read_text(), TWO)
                self.assertFalse((self.lake / "After.tex").exists())
        self.assertTrue(self.ed.open(str(self.main)))
        self.assertIn(b"Recovered text.", self.ed.buf.data())
        self.assertTrue(self.ed.save())
        self.assertTrue(self.act("rename", path=two, name="second")["ok"])
        self.assertIn("Recovered text.", self.main.read_text())
        self.assertIn(r"\include{second}", self.main.read_text())

    def test_rename_checks_source_and_destination(self):
        two, new = self.lake / "two.tex", self.lake / "new.tex"
        new.write_text("Old file.")
        pending = self.draft(new)
        new.unlink()
        self.assertIn("new.tex", self.act("rename", path=str(two), name="new"))
        self.assertTrue(pending.exists())
        source = self.draft(two)
        self.assertIn("two.tex", self.act("rename", path=str(two), name="elsewhere"))
        self.assertIn("two.tex", self.act("remove", path=str(two)))
        self.assertTrue(source.exists())
        self.assertEqual(two.read_text(), TWO)

    def test_restore_keeps_undo_available_while_recovery_is_pending(self):
        two = self.lake / "two.tex"
        token = self.act("remove", path=str(two))["undo"]
        p = self.draft(self.main)  # the remove operation already cached the main file
        self.assertIn("main.tex", self.act("restore", undo=token))
        self.assertTrue(p.exists())
        self.assertFalse(two.exists())
        self.assertTrue(self.ed.open(str(self.main)))
        self.assertIn(b"Recovered text.", self.ed.buf.data())
        self.assertTrue(self.ed.save())
        self.assertTrue(self.act("restore", undo=token)["ok"])
        self.assertEqual(two.read_text(), TWO)
        self.assertIn("Recovered text.", self.main.read_text())

    def test_remove_same_name_in_same_second(self):
        a, b = self.lake / "notes.tex", self.library / "boats/notes.tex"
        b.write_text("A different note.")
        before = a.read_bytes(), b.read_bytes()
        with patch.object(self.t.time, "strftime", return_value="20000101-000000-"):
            tokens = [self.act("remove", path=str(p))["undo"] for p in (a, b)]
        self.assertNotEqual(*tokens)
        for token in reversed(tokens):
            self.assertTrue(self.act("restore", undo=token)["ok"])
        self.assertEqual((a.read_bytes(), b.read_bytes()), before)


if __name__ == "__main__":
    unittest.main()
