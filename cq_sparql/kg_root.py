#!/usr/bin/env python3
"""Resolve the repository root and check that inputs exist.

Root resolution, first hit wins: --root DIR on the command line, the GDPR_KG_ROOT
environment variable, then the parent of this file's directory. A missing input exits
with code 2, distinct from a failed check (exit 1).
"""
import hashlib
import os
import sys

EXIT_MISSING_INPUT = 2

def resolve_root(argv=None):
    """Return the absolute, normalised repository root for this run."""
    argv = list(sys.argv if argv is None else argv)
    root = None
    for i, a in enumerate(argv):
        if a == '--root' and i + 1 < len(argv):
            root = argv[i + 1]
            break
        if a.startswith('--root='):
            root = a.split('=', 1)[1]
            break
    if root is None:
        root = os.environ.get('GDPR_KG_ROOT') or None
    if root is None:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    return os.path.normpath(os.path.abspath(root))

def strip_root_args(argv=None):
    """argv with --root/--root=... removed, so existing flag parsing (-v etc.)
    is unaffected by the new option."""
    argv = list(sys.argv if argv is None else argv)
    out, skip = [], False
    for a in argv:
        if skip:
            skip = False
            continue
        if a == '--root':
            skip = True
            continue
        if a.startswith('--root='):
            continue
        out.append(a)
    return out

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()

def require(*paths, **kw):
    """Exit 2 with a named message if any input is missing.

    Distinct from the exit 1 a runner uses for 'the counts do not match', so a wrong
    tree is never mistaken for a failed check.
    """
    code = kw.pop("code", EXIT_MISSING_INPUT)
    assert not kw, "unexpected kwargs: %r" % sorted(kw)
    missing = [p for p in paths if not os.path.isfile(p)]
    if missing:
        sys.stderr.write(
            "[INPUT MISSING] this is a PATH failure, not a CQ failure"
           ":\n")
        for p in missing:
            sys.stderr.write("    not found: %s\n" % p)
        sys.stderr.write(
            "    Pass --root <dir> or set GDPR_KG_ROOT to the tree holding "
            "ontology/ and articles/.\n")
        sys.exit(code)
    return paths[0] if len(paths) == 1 else paths

def provenance(root, tbox, extra=()):
    """Print the resolved root and the sha256 of the TBox actually read.

    Every runner calls this before it loads anything, so the printed counts can
    never be read back without knowing which bytes produced them. `extra` takes
    (label, path) pairs for shapes or fixture graphs.
    """
    print("[ROOT] %s" % root)
    print("[TBOX] %s" % os.path.relpath(tbox, root).replace(os.sep, '/'))
    print("       sha256=%s" % sha256(tbox))
    for label, p in extra:
        print("[%s] %s" % (label, os.path.relpath(p, root).replace(os.sep, '/')))
        print("       sha256=%s" % sha256(p))
