# LAB Storage Management — maintainer utility

Linux, Python standard library, local only. This utility lives in the repository and is deliberately not installed into project skills or exposed as a native agent tool. It does not change the alpha.10.1 skill, CORE schema, frozen treatments or experiment conditions.

## Policy

- Inventory all of `${XDG_DATA_HOME:-$HOME/.local/share}/morphe`. Warn at 1024 MiB (1,073,741,824 bytes). This is an advisory threshold returned by stats, not a hard quota, scheduled scan or automatic deletion trigger.
- Keep at least 30 days from explicit completion registration AND the last observed file metadata change. Never infer completion or age eligibility from directory names or mtime alone. Unknown experiments are protected by default.
- All visual-lab (including historical PULSE/UMBRAL fixtures), atlas and runs are outside deletion scope. Only direct subdirectories of evaluations may be registered as disposable and deleted. Mark any additional reference evaluation as protected. Protection cannot be removed by this CLI.
- All known CORE projects (even terminal ones) and bindings in the configured XDG state store are protected. Missing or malformed state during a cleanup decision refuses the operation. Legacy unbound evaluation processes are not automatically discoverable: the maintainer must stop jobs and attest inactivity before registering or applying. Do not run cleanup concurrently with evaluation or CORE processes. The lock coordinates this CLI only, not other processes running as the same OS user.
- No wildcard/bulk deletion, symlink traversal or mounted subtree deletion. Refuse noncanonical roots, symlinks and non-user-owned or special entries within a deletion target. No access to Kilo cache, package stores or unrelated home folders. Local metadata is private (0600), with atomic registry replacement and an advisory lock.

## Commands

Run from the repository:

    pnpm run lab:storage stats
    pnpm run lab:storage list

Stats includes allocated bytes, disk free, warning and top-level directory sizes. Hardlinks are counted once per tree, group subtotals may overlap, and no exact reclaimed-byte estimate is promised. Mounts on other devices are not traversed from the root; inspect filesystem-specific figures separately. List reports direct evaluation and visual-lab directories, largest first; registered does not mean eligible. Inventory reads no file contents other than the private registry.

Example lifecycle (use an actual reviewed ID, never a wildcard):

    pnpm run lab:storage protect evaluations/reference-example
    pnpm run lab:storage complete evaluations/disposable-example --confirm-inactive
    pnpm run lab:storage prune evaluations/disposable-example --dry-run

After the retention period, if eligible, dry-run returns a confirmation digest tied to the exact target, completion record and file-tree metadata. A changed tree requires fresh completion registration and retention. Only after reviewing the plan and closing all jobs, explicitly run:

    pnpm run lab:storage prune evaluations/disposable-example --apply --confirm <digest> --confirm-inactive

This is irreversible deletion, not archive or trash. Revalidates protection, bindings, age, metadata and confirmation under the lock. If an error occurs mid-deletion, do not assume rollback; inspect the target. The digest is a metadata consistency check, not a cryptographic hash of every file's content or protection against a hostile concurrent process.

Archiving and relocation are separate future operations; avoid compressing gigabytes onto a nearly full partition. Do not remove legacy experiments or caches by hand solely because a folder is large. This utility does not change the existing data directory or relocate bindings.

## Verification

    python3 -m unittest discover -s tests -p test_lab_storage.py -v

Twelve isolated tests on temporary synthetic directories cover dry-run, authorized deletion, retention, reference protection, run/binding protection, change invalidation, path/symlink rejection, private registry and fail-closed unknown run. Full repository regression and actual maintainer inventory are pending. No real data deleted.
