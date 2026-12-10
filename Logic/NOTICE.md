# Vendored: Logic/Kernel from lexifina/lean-us-law

- Upstream: https://github.com/lexifina/lean-us-law, directory `Logic/Kernel/`
- Commit: `07d1dc154aefdea4e156a0fdb794ed8ac71d43cc` (2026-12-10)
- Licence: CC0 1.0 Universal (`LICENSE-lean-us-law`)
- Files are byte-identical to upstream; `KERNEL.sha256` holds their hashes. Do not edit them here: put changes and
  additions in `LeanLaw/`, so an upstream update stays a plain copy.
- `Kernel.lean` (the library root that imports the thirteen files) is ours.

Check: `cd Logic/Kernel && sha256sum -c ../KERNEL.sha256` (hashes of the upstream bytes, LF line endings; `.gitattributes`
keeps them LF on every platform). Each file's `git hash-object` equals its blob at the upstream commit.
